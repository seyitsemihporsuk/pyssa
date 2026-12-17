"""Kullanici Python kodunu guvenli sekilde calistirir ve gorevleri dogrular."""

from __future__ import annotations

import ast
import builtins
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from contextlib import redirect_stderr, redirect_stdout
from typing import Any

from hata_rehberi import hatayi_yorumla

YASAKLI_MODULLER = {
    "os",
    "subprocess",
    "shutil",
    "socket",
    "ctypes",
    "sys",
    "importlib",
    "pathlib",
    "builtins",
    "http",
    "urllib",
    "multiprocessing",
    "threading",
    "signal",
    "webbrowser",
    "winreg",
}

YASAKLI_FONKSIYONLAR = {
    "eval",
    "exec",
    "compile",
    "__import__",
}

ZAMAN_ASIMI_SN = 3.0
MAKS_CIKTI_KARAKTER = 4000
KONTROL_AYIRICI = "__PYSS_KONTROL_SONUCU__"
_GOMULU_KILIT = threading.Lock()


def _gomulu_mod_mu() -> bool:
    """Android Chaquopy gibi ayri python sureci baslatilamayan gomulu ortamlari algilar."""
    return os.environ.get("PYSS_EMBEDDED") == "1"


def guvenlik_kontrolu(kod: str) -> str | None:
    """Basit AST taramasi ile guvenli olmayan cagrilari engeller."""
    try:
        agac = ast.parse(kod)
    except SyntaxError:
        return None

    for dugum in ast.walk(agac):
        if isinstance(dugum, ast.Import):
            for alias in dugum.names:
                kok = alias.name.split(".")[0]
                if kok in YASAKLI_MODULLER:
                    return f"SecurityError: '{kok}' modülü Pyss öğrenme ortamında güvenlik nedeniyle kullanılamaz."
        elif isinstance(dugum, ast.ImportFrom) and dugum.module:
            kok = dugum.module.split(".")[0]
            if kok in YASAKLI_MODULLER:
                return f"SecurityError: '{kok}' modülü Pyss öğrenme ortamında güvenlik nedeniyle kullanılamaz."
        elif isinstance(dugum, ast.Call):
            if isinstance(dugum.func, ast.Name) and dugum.func.id in YASAKLI_FONKSIYONLAR:
                return f"SecurityError: '{dugum.func.id}()' fonksiyonu güvenlik nedeniyle kısıtlanmıştır."
    return None


def _guvenli_open_olustur(kok_dizin: str, orig_open: Any) -> Any:
    """Dosya erisimini yalnizca verilen gecici klasorle sinirlayan open() sarmalayicisi."""
    gercek_kok = os.path.realpath(kok_dizin)

    def _guvenli_open(file: Any, *args: Any, **kwargs: Any) -> Any:
        if isinstance(file, int):
            raise PermissionError("Güvenlik: Sayısal dosya tanıtıcısı kullanılamaz.")
        yol = os.fspath(file)
        if os.path.isabs(yol):
            raise PermissionError(
                "Güvenlik: Yalnızca çalışma klasörü içindeki sade dosya adları kullanılabilir."
            )
        hedef = os.path.realpath(os.path.join(gercek_kok, yol))
        if hedef != gercek_kok and not hedef.startswith(gercek_kok + os.sep):
            raise PermissionError("Güvenlik: Çalışma klasörü dışındaki dosyalara erişilemez.")
        return orig_open(hedef, *args, **kwargs)

    return _guvenli_open


def _guvenli_runner_kodu_olustur(kod: str) -> str:
    """Dosya erisimini sinirlayan ve input() destekleyen calistirici kodu uretir."""
    return f"""
import builtins
import os
import sys
import traceback

_PYSS_ROOT = os.path.realpath(os.getcwd())
_ORIG_OPEN = builtins.open


def _guvenli_open(file, *args, **kwargs):
    if isinstance(file, int):
        raise PermissionError("Güvenlik: Sayısal dosya tanıtıcısı kullanılamaz.")
    yol = os.fspath(file)
    if os.path.isabs(yol):
        raise PermissionError("Güvenlik: Yalnızca çalışma klasörü içindeki sade dosya adları kullanılabilir.")
    hedef = os.path.realpath(os.path.join(_PYSS_ROOT, yol))
    if hedef != _PYSS_ROOT and not hedef.startswith(_PYSS_ROOT + os.sep):
        raise PermissionError("Güvenlik: Çalışma klasörü dışındaki dosyalara erişilemez.")
    return _ORIG_OPEN(hedef, *args, **kwargs)


def _pyss_input(prompt=""):
    if prompt:
        sys.stdout.write(str(prompt))
        sys.stdout.flush()
    satir = sys.stdin.readline()
    if satir == "":
        raise EOFError("input() için girdi satırı kalmadı.")
    deger = satir.rstrip("\\r\\n")
    sys.stdout.write(deger + "\\n")
    sys.stdout.flush()
    return deger


builtins.open = _guvenli_open
builtins.input = _pyss_input
_pyss_user_code = {kod!r}
_pyss_ns = {{"__name__": "__main__"}}

try:
    _compiled = compile(_pyss_user_code, "kodun.py", "exec")
    exec(_compiled, _pyss_ns)
except Exception:
    tb_lines = traceback.format_exc().splitlines()
    filtreli = []
    atla = False
    for line in tb_lines:
        if "_pyss_runner.py" in line:
            atla = True
            continue
        if atla and line.startswith("    "):
            atla = False
            continue
        atla = False
        filtreli.append(line)
    raise SystemExit("\\n".join(filtreli))
"""


def _kodu_gomulu_calistir(kod: str, stdin_metni: str) -> dict[str, Any]:
    """Android gomulu Python ortaminda kodu guvenli is parcacigi icinde calistirir."""
    baslangic = time.perf_counter()
    sonuc_kutusu: dict[str, Any] = {"bitti": False, "cikti": "", "hata": "", "basarili": False}

    with _GOMULU_KILIT:
        with tempfile.TemporaryDirectory(prefix="pyss_emb_") as gecici_dizin:
            eski_cwd = os.getcwd()
            orig_open = builtins.open
            orig_input = builtins.input
            stdout_buf = io.StringIO()
            stderr_buf = io.StringIO()
            stdin_satirlari = iter(stdin_metni.splitlines())

            def _gomulu_input(prompt: Any = "") -> str:
                if prompt:
                    stdout_buf.write(str(prompt))
                try:
                    deger = next(stdin_satirlari)
                except StopIteration as exc:
                    raise EOFError("input() için girdi satırı kalmadı.") from exc
                stdout_buf.write(deger + "\n")
                return deger

            def _calistir_hedef() -> None:
                try:
                    os.chdir(gecici_dizin)
                    builtins.open = _guvenli_open_olustur(gecici_dizin, orig_open)
                    builtins.input = _gomulu_input
                    ns: dict[str, Any] = {"__name__": "__main__"}
                    with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
                        derli = compile(kod, "kodun.py", "exec")
                        exec(derli, ns)
                    sonuc_kutusu["basarili"] = True
                except Exception:
                    tb = traceback.format_exc().splitlines()
                    filtreli = [
                        satir for satir in tb if "kod_calistirici.py" not in satir
                    ]
                    sonuc_kutusu["hata"] = "\n".join(filtreli)
                    sonuc_kutusu["basarili"] = False
                finally:
                    builtins.open = orig_open
                    builtins.input = orig_input
                    try:
                        os.chdir(eski_cwd)
                    except OSError:
                        pass
                    sonuc_kutusu["cikti"] = stdout_buf.getvalue()
                    if stderr_buf.getvalue() and not sonuc_kutusu["hata"]:
                        sonuc_kutusu["hata"] = stderr_buf.getvalue()
                    sonuc_kutusu["bitti"] = True

            is_parcacigi = threading.Thread(target=_calistir_hedef, daemon=True)
            is_parcacigi.start()
            is_parcacigi.join(timeout=ZAMAN_ASIMI_SN)

            if not sonuc_kutusu["bitti"]:
                builtins.open = orig_open
                builtins.input = orig_input
                try:
                    os.chdir(eski_cwd)
                except OSError:
                    pass
                sure_ms = int((time.perf_counter() - baslangic) * 1000)
                hata_mesaji = "TimeoutError: Kodun 3 saniyeden uzun sürdü."
                return {
                    "basarili": False,
                    "cikti": "",
                    "hata": hata_mesaji,
                    "hata_rehberi": hatayi_yorumla(hata_mesaji),
                    "sure_ms": sure_ms,
                }

    sure_ms = int((time.perf_counter() - baslangic) * 1000)
    cikti = _ciktiyi_kirp(sonuc_kutusu["cikti"])
    hata = _ciktiyi_kirp(sonuc_kutusu["hata"])
    if not sonuc_kutusu["basarili"]:
        return {
            "basarili": False,
            "cikti": cikti,
            "hata": hata,
            "hata_rehberi": hatayi_yorumla(hata),
            "sure_ms": sure_ms,
        }
    return {
        "basarili": True,
        "cikti": cikti,
        "hata": "",
        "hata_rehberi": None,
        "sure_ms": sure_ms,
    }


def kodu_calistir(kod: str, girdiler: str = "") -> dict[str, Any]:
    """Kullanicinin Python kodunu guvenli surecte veya gomulu ortamda calistirir."""
    if not kod or not kod.strip():
        return {
            "basarili": False,
            "cikti": "",
            "hata": "Çalıştırılacak bir kod yazmadın.",
            "hata_rehberi": {
                "tur": "EmptyCode",
                "baslik": "Kod Alanı Boş",
                "satir": None,
                "aciklama": "Henüz çalıştırılacak bir Python komutu yazılmamış.",
                "ipucu": 'Örneğin print("Merhaba Pyss") yazarak başlayabilirsin.',
                "orijinal": "",
            },
            "sure_ms": 0,
        }

    guvenlik_hatasi = guvenlik_kontrolu(kod)
    if guvenlik_hatasi:
        return {
            "basarili": False,
            "cikti": "",
            "hata": guvenlik_hatasi,
            "hata_rehberi": hatayi_yorumla(guvenlik_hatasi),
            "sure_ms": 0,
        }

    stdin_metni = str(girdiler or "")
    if _gomulu_mod_mu():
        return _kodu_gomulu_calistir(kod, stdin_metni)

    if stdin_metni and not stdin_metni.endswith("\n"):
        stdin_metni += "\n"

    baslangic = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="pyss_run_") as gecici_dizin:
        runner_yolu = os.path.join(gecici_dizin, "_pyss_runner.py")
        with open(runner_yolu, "w", encoding="utf-8") as dosya:
            dosya.write(_guvenli_runner_kodu_olustur(kod))

        try:
            sonuc = subprocess.run(
                [sys.executable, "-X", "utf8", "-u", runner_yolu],
                cwd=gecici_dizin,
                input=stdin_metni,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=ZAMAN_ASIMI_SN,
            )
        except subprocess.TimeoutExpired:
            sure_ms = int((time.perf_counter() - baslangic) * 1000)
            hata_mesaji = "TimeoutError: Kodun 3 saniyeden uzun sürdü."
            return {
                "basarili": False,
                "cikti": "",
                "hata": hata_mesaji,
                "hata_rehberi": hatayi_yorumla(hata_mesaji),
                "sure_ms": sure_ms,
            }

    sure_ms = int((time.perf_counter() - baslangic) * 1000)
    cikti = _ciktiyi_kirp(sonuc.stdout)
    hata = _ciktiyi_kirp(sonuc.stderr)

    if sonuc.returncode != 0:
        return {
            "basarili": False,
            "cikti": cikti,
            "hata": hata,
            "hata_rehberi": hatayi_yorumla(hata),
            "sure_ms": sure_ms,
        }

    return {
        "basarili": True,
        "cikti": cikti,
        "hata": "",
        "hata_rehberi": None,
        "sure_ms": sure_ms,
    }


def _ast_ifade_var_mi(agac: ast.AST, ifade: str) -> bool:
    """Gerekli yapiyi ham metin yerine AST dugumleri uzerinden dogrular (yorum/metin hilesini engeller)."""
    hedef = ifade.strip()
    dugumler = list(ast.walk(agac))

    if hedef == "for":
        return any(isinstance(n, (ast.For, ast.AsyncFor, ast.comprehension)) for n in dugumler)
    if hedef == "while":
        return any(isinstance(n, ast.While) for n in dugumler)
    if hedef == "if":
        return any(
            isinstance(n, (ast.If, ast.IfExp))
            or (isinstance(n, ast.comprehension) and bool(n.ifs))
            for n in dugumler
        )
    if hedef in {"else", "else:"}:
        return any(
            (isinstance(n, ast.If) and bool(n.orelse)) or isinstance(n, ast.IfExp)
            for n in dugumler
        )
    if hedef == "elif":
        return any(
            isinstance(n, ast.If)
            and len(n.orelse) == 1
            and isinstance(n.orelse[0], ast.If)
            for n in dugumler
        )
    if hedef == "return":
        return any(isinstance(n, ast.Return) for n in dugumler)
    if hedef == "yield":
        return any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in dugumler)
    if hedef in {"try", "try:"}:
        return any(isinstance(n, ast.Try) for n in dugumler)
    if hedef == "except":
        return any(isinstance(n, ast.ExceptHandler) for n in dugumler)
    if hedef.startswith("except "):
        hata_turu = hedef[len("except ") :].strip().rstrip(":")
        return any(
            isinstance(n, ast.ExceptHandler)
            and n.type is not None
            and _ast_ifade_var_mi(n.type, hata_turu)
            for n in dugumler
        )
    if hedef == "with":
        return any(isinstance(n, (ast.With, ast.AsyncWith)) for n in dugumler)
    if hedef.startswith("with "):
        ic_hedef = hedef[len("with ") :].strip()
        return any(
            isinstance(n, (ast.With, ast.AsyncWith))
            and any(_ast_ifade_var_mi(item.context_expr, ic_hedef) for item in n.items)
            for n in dugumler
        )
    if hedef == "import":
        return any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in dugumler)
    if hedef.startswith("import "):
        modul = hedef[len("import ") :].strip()
        for n in dugumler:
            if isinstance(n, ast.Import) and any(a.name == modul for a in n.names):
                return True
            if isinstance(n, ast.ImportFrom) and n.module == modul:
                return True
        return False
    if hedef == "lambda":
        return any(isinstance(n, ast.Lambda) for n in dugumler)
    if hedef == "assert":
        return any(isinstance(n, ast.Assert) for n in dugumler)
    if hedef.startswith("def "):
        ad = hedef[4:].split("(", 1)[0].strip().rstrip(":")
        return any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == ad for n in dugumler)
    if hedef.startswith("class "):
        ad = hedef[6:].strip().rstrip("():")
        return any(isinstance(n, ast.ClassDef) and n.name == ad for n in dugumler)
    if hedef.startswith("@"):
        dec_ad = hedef[1:].strip()
        for n in dugumler:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                for dec in n.decorator_list:
                    if isinstance(dec, ast.Name) and dec.id == dec_ad:
                        return True
                    if isinstance(dec, ast.Attribute) and dec.attr == dec_ad:
                        return True
                    if isinstance(dec, ast.Call):
                        fn = dec.func
                        if isinstance(fn, ast.Name) and fn.id == dec_ad:
                            return True
                        if isinstance(fn, ast.Attribute) and fn.attr == dec_ad:
                            return True
        return False
    if hedef == "//":
        return any(isinstance(n, ast.FloorDiv) for n in dugumler)
    if hedef == "%":
        return any(isinstance(n, ast.Mod) for n in dugumler)
    if hedef == "**":
        return any(isinstance(n, ast.Pow) for n in dugumler)
    karsilastirma_op = {
        "==": ast.Eq,
        "!=": ast.NotEq,
        ">=": ast.GtE,
        "<=": ast.LtE,
        ">": ast.Gt,
        "<": ast.Lt,
    }
    if hedef in karsilastirma_op:
        op_turu = karsilastirma_op[hedef]
        return any(
            isinstance(n, ast.Compare) and any(isinstance(op, op_turu) for op in n.ops)
            for n in dugumler
        )
    if "." in hedef and not hedef.endswith(".txt") and not hedef.endswith(".json") and not hedef.endswith(".csv"):
        parcalar = hedef.rstrip("(").split(".", 1)
        if len(parcalar) == 2 and all(p.isidentifier() for p in parcalar):
            nesne_ad, ozellik_ad = parcalar
            for n in dugumler:
                if (
                    isinstance(n, ast.Attribute)
                    and n.attr == ozellik_ad
                    and isinstance(n.value, ast.Name)
                    and n.value.id == nesne_ad
                ):
                    return True
            return False
    if hedef in {"[", "]"}:
        return any(isinstance(n, (ast.List, ast.ListComp, ast.Subscript)) for n in dugumler)
    if hedef.endswith("["):
        hedef_ad = hedef[:-1].strip()
        return any(
            isinstance(n, ast.Subscript)
            and isinstance(n.value, ast.Name)
            and n.value.id == hedef_ad
            for n in dugumler
        )
    if hedef.endswith("("):
        cagri_ad = hedef[:-1].strip().lstrip(".")
        for n in dugumler:
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name) and n.func.id == cagri_ad:
                    return True
                if isinstance(n.func, ast.Attribute) and n.func.attr == cagri_ad:
                    return True
        return False
    if "=" in hedef and not any(op in hedef for op in ("==", "!=", "<=", ">=")):
        anahtar, deger_str = [p.strip() for p in hedef.split("=", 1)]
        for n in dugumler:
            if isinstance(n, ast.Call):
                for kw in n.keywords:
                    if kw.arg == anahtar:
                        if deger_str == "True" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                            return True
                        if deger_str == "False" and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                            return True
                        if isinstance(kw.value, ast.Constant) and str(kw.value.value) == deger_str.strip("\"'"):
                            return True
        return False

    # Tanimlayici, nitelik, modul veya gercek metin sabiti (yorumlar haric)
    for n in dugumler:
        if isinstance(n, ast.Name) and n.id == hedef:
            return True
        if isinstance(n, ast.Attribute) and n.attr == hedef:
            return True
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == hedef:
            return True
        if isinstance(n, ast.arg) and n.arg == hedef:
            return True
        if isinstance(n, ast.alias) and (n.name == hedef or n.asname == hedef):
            return True
        if isinstance(n, ast.ImportFrom) and n.module == hedef:
            return True
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and hedef in n.value:
            return True
    return False


def gorevi_kontrol_et(kod: str, ders: dict[str, Any]) -> dict[str, Any]:
    """Kullanicinin kodunu calistirir ve ders gorevinin kurallarina gore dogrular."""
    calistirma = kodu_calistir(kod)
    if not calistirma["basarili"]:
        return {
            "gecti": False,
            "mesaj": "Kodunda bir hata oluştu. Aşağıdaki Türkçe hata rehberine bakarak düzeltebilirsin.",
            "detaylar": [],
            **calistirma,
        }

    gorev = ders.get("gorev", {})
    detaylar: list[dict[str, Any]] = []
    tum_basarili = True

    agac: ast.AST | None = None
    try:
        agac = ast.parse(kod)
    except SyntaxError:
        agac = None

    for ifade in gorev.get("gerekli_ifadeler", []):
        var_mi = _ast_ifade_var_mi(agac, ifade) if agac is not None else False
        detaylar.append(
            {
                "kural": f"Kod içinde '{ifade}' kullanımı",
                "gecti": var_mi,
                "aciklama": "Tamam" if var_mi else f"Çözümünde '{ifade}' yapısını gerçek kod olarak kullanmalısın.",
            }
        )
        if not var_mi:
            tum_basarili = False

    beklenen_cikti = gorev.get("beklenen_cikti")
    if beklenen_cikti is not None:
        gercek_norm = _metni_normalize_et(calistirma["cikti"])
        beklenen_norm = _metni_normalize_et(beklenen_cikti)
        eslesti = gercek_norm == beklenen_norm
        detaylar.append(
            {
                "kural": "Beklenen ekran çıktısı",
                "gecti": eslesti,
                "aciklama": (
                    "Çıktı birebir eşleşti!"
                    if eslesti
                    else f"Beklenen: '{beklenen_norm}', Senin çıktın: '{gercek_norm or '(boş)'}'"
                ),
            }
        )
        if not eslesti:
            tum_basarili = False

    gerekli_degiskenler = gorev.get("gerekli_degiskenler") or {}
    fonksiyon_testleri = gorev.get("fonksiyon_testleri") or []
    if gerekli_degiskenler or fonksiyon_testleri:
        ek_sonuclar = _ek_testleri_calistir(kod, gerekli_degiskenler, fonksiyon_testleri)
        for madde in ek_sonuclar:
            detaylar.append(madde)
            if not madde["gecti"]:
                tum_basarili = False

    mesaj = (
        "Harika! Görevi başarıyla tamamladın!"
        if tum_basarili
        else "Kodun çalıştı ama henüz görevin tüm şartlarını karşılamıyor. Kontrol listesine göz at."
    )

    return {
        "gecti": tum_basarili,
        "mesaj": mesaj,
        "detaylar": detaylar,
        **calistirma,
    }


def _ek_testleri_gomulu_calistir(
    kod: str,
    gerekli_degiskenler: dict[str, Any],
    fonksiyon_testleri: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Android gomulu ortamda degisken ve fonksiyon dogrulamasini calistirir."""
    sonuclar: list[dict[str, Any]] = []
    with _GOMULU_KILIT:
        with tempfile.TemporaryDirectory(prefix="pyss_chk_") as gecici_dizin:
            eski_cwd = os.getcwd()
            orig_open = builtins.open
            try:
                os.chdir(gecici_dizin)
                builtins.open = _guvenli_open_olustur(gecici_dizin, orig_open)
                ns: dict[str, Any] = {"__name__": "__main__"}
                with redirect_stdout(io.StringIO()):
                    exec(compile(kod, "kodun.py", "exec"), ns)

                for k, v in gerekli_degiskenler.items():
                    if k not in ns:
                        sonuclar.append(
                            {
                                "kural": f"Değişken: {k}",
                                "gecti": False,
                                "aciklama": f"'{k}' değişkeni tanımlanmamış.",
                            }
                        )
                    else:
                        gercek = ns[k]
                        ok = (gercek == v) and (type(gercek) is type(v))
                        sonuclar.append(
                            {
                                "kural": f"Değişken: {k} = {v!r}",
                                "gecti": ok,
                                "aciklama": (
                                    "Doğru değer ve veri tipi!"
                                    if ok
                                    else f"Beklenen {v!r} ({type(v).__name__}), bulunan {gercek!r} ({type(gercek).__name__})."
                                ),
                            }
                        )

                for test in fonksiyon_testleri:
                    ad = test["ad"]
                    args = test["argumanlar"]
                    beklenen = test["beklenen"]
                    fn = ns.get(ad)
                    if not callable(fn):
                        sonuclar.append(
                            {
                                "kural": f"Fonksiyon testi: {ad}({', '.join(map(str, args))})",
                                "gecti": False,
                                "aciklama": f"'{ad}' adında çağrılabilir bir fonksiyon bulunamadı.",
                            }
                        )
                        continue
                    try:
                        with redirect_stdout(io.StringIO()):
                            sonuc = fn(*args)
                        ok = sonuc == beklenen
                        sonuclar.append(
                            {
                                "kural": f"Fonksiyon testi: {ad}({', '.join(map(str, args))})",
                                "gecti": ok,
                                "aciklama": (
                                    f"Doğru sonuç: {sonuc}"
                                    if ok
                                    else f"Beklenen {beklenen}, fonksiyonun döndürdüğü değer: {sonuc}."
                                ),
                            }
                        )
                    except Exception as exc:
                        sonuclar.append(
                            {
                                "kural": f"Fonksiyon testi: {ad}({', '.join(map(str, args))})",
                                "gecti": False,
                                "aciklama": f"Fonksiyon çağrılırken hata oluştu: {exc}",
                            }
                        )
            except Exception as exc:
                sonuclar.append(
                    {
                        "kural": "Ek doğrulama testleri",
                        "gecti": False,
                        "aciklama": f"Doğrulama hatası: {exc}",
                    }
                )
            finally:
                builtins.open = orig_open
                try:
                    os.chdir(eski_cwd)
                except OSError:
                    pass
    return sonuclar


def _ek_testleri_calistir(
    kod: str,
    gerekli_degiskenler: dict[str, Any],
    fonksiyon_testleri: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Degisken degerlerini ve fonksiyon ciktilarini izole surecte veya gomulu ortamda dogrular."""
    if _gomulu_mod_mu():
        return _ek_testleri_gomulu_calistir(kod, gerekli_degiskenler, fonksiyon_testleri)

    kontrol_kodu = f"""
import builtins
import io
import json
import os
from contextlib import redirect_stdout

_PYSS_ROOT = os.path.realpath(os.getcwd())
_ORIG_OPEN = builtins.open


def _guvenli_open(file, *args, **kwargs):
    if isinstance(file, int):
        raise PermissionError("Güvenlik: Sayısal dosya tanıtıcısı kullanılamaz.")
    yol = os.fspath(file)
    if os.path.isabs(yol):
        raise PermissionError("Güvenlik: Yalnızca çalışma klasörü içindeki sade dosya adları kullanılabilir.")
    hedef = os.path.realpath(os.path.join(_PYSS_ROOT, yol))
    if hedef != _PYSS_ROOT and not hedef.startswith(_PYSS_ROOT + os.sep):
        raise PermissionError("Güvenlik: Çalışma klasörü dışındaki dosyalara erişilemez.")
    return _ORIG_OPEN(hedef, *args, **kwargs)


builtins.open = _guvenli_open

_pyss_user_code = {kod!r}
_pyss_vars_spec = {gerekli_degiskenler!r}
_pyss_fn_tests = {fonksiyon_testleri!r}

_pyss_ns = {{"__name__": "__main__"}}
_pyss_results = []

with redirect_stdout(io.StringIO()):
    exec(compile(_pyss_user_code, "kodun.py", "exec"), _pyss_ns)

for _k, _v in _pyss_vars_spec.items():
    if _k not in _pyss_ns:
        _pyss_results.append({{
            "kural": f"Değişken: {{_k}}",
            "gecti": False,
            "aciklama": f"'{{_k}}' değişkeni tanımlanmamış."
        }})
    else:
        _gercek = _pyss_ns[_k]
        _ok = (_gercek == _v) and (type(_gercek) is type(_v))
        _pyss_results.append({{
            "kural": f"Değişken: {{_k}} = {{_v!r}}",
            "gecti": _ok,
            "aciklama": "Doğru değer ve veri tipi!" if _ok else f"Beklenen {{_v!r}} ({{type(_v).__name__}}), bulunan {{_gercek!r}} ({{type(_gercek).__name__}})."
        }})

for _test in _pyss_fn_tests:
    _ad = _test["ad"]
    _args = _test["argumanlar"]
    _beklenen = _test["beklenen"]
    _fn = _pyss_ns.get(_ad)
    if not callable(_fn):
        _pyss_results.append({{
            "kural": f"Fonksiyon testi: {{_ad}}({{', '.join(map(str, _args))}})",
            "gecti": False,
            "aciklama": f"'{{_ad}}' adında çağrılabilir bir fonksiyon bulunamadı."
        }})
        continue
    try:
        with redirect_stdout(io.StringIO()):
            _sonuc = _fn(*_args)
        _ok = (_sonuc == _beklenen)
        _pyss_results.append({{
            "kural": f"Fonksiyon testi: {{_ad}}({{', '.join(map(str, _args))}})",
            "gecti": _ok,
            "aciklama": f"Doğru sonuç: {{_sonuc}}" if _ok else f"Beklenen {{_beklenen}}, fonksiyonun döndürdüğü değer: {{_sonuc}}."
        }})
    except Exception as _exc:
        _pyss_results.append({{
            "kural": f"Fonksiyon testi: {{_ad}}({{', '.join(map(str, _args))}})",
            "gecti": False,
            "aciklama": f"Fonksiyon çağrılırken hata oluştu: {{_exc}}"
        }})

print({KONTROL_AYIRICI!r})
print(json.dumps(_pyss_results, ensure_ascii=False))
"""
    with tempfile.TemporaryDirectory(prefix="pyss_check_") as gecici_dizin:
        dosya_yolu = os.path.join(gecici_dizin, "kontrol.py")
        with open(dosya_yolu, "w", encoding="utf-8") as dosya:
            dosya.write(kontrol_kodu)

        try:
            sonuc = subprocess.run(
                [sys.executable, "-X", "utf8", "-u", dosya_yolu],
                cwd=gecici_dizin,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=ZAMAN_ASIMI_SN,
            )
        except subprocess.TimeoutExpired:
            return [
                {
                    "kural": "Ek doğrulama testleri",
                    "gecti": False,
                    "aciklama": "Test çalıştırılırken zaman aşımı oluştu.",
                }
            ]

    if sonuc.returncode == 0 and KONTROL_AYIRICI in sonuc.stdout:
        json_bolumu = sonuc.stdout.split(KONTROL_AYIRICI, 1)[1].strip()
        try:
            return json.loads(json_bolumu)
        except json.JSONDecodeError:
            pass

    return [
        {
            "kural": "Ek doğrulama testleri",
            "gecti": False,
            "aciklama": "Değişken veya fonksiyon doğrulaması tamamlanamadı.",
        }
    ]


def _metni_normalize_et(metin: str) -> str:
    satirlar = [satir.rstrip() for satir in metin.replace("\r\n", "\n").split("\n")]
    return "\n".join(satirlar).strip()


def _ciktiyi_kirp(metin: str) -> str:
    if len(metin) > MAKS_CIKTI_KARAKTER:
        return metin[:MAKS_CIKTI_KARAKTER] + "\n... (çıktı çok uzun olduğu için kısaltıldı)"
    return metin


def kodu_adim_adim_izle(
    kod: str,
    girdiler: str = "",
    max_adim: int = 120,
) -> dict[str, Any]:
    """Kullanicinin Python kodunu sys.settrace ile satir satir izleyip degisken durumlarini dondurur."""
    if not kod or not kod.strip():
        return {
            "basarili": False,
            "adimlar": [],
            "cikti": "",
            "hata": "İzlemek için önce Python kodu yazmalısın.",
            "hata_rehberi": None,
        }

    guvenlik_hatasi = guvenlik_kontrolu(kod)
    if guvenlik_hatasi:
        return {
            "basarili": False,
            "adimlar": [],
            "cikti": "",
            "hata": guvenlik_hatasi,
            "hata_rehberi": hatayi_yorumla(guvenlik_hatasi),
        }

    adimlar: list[dict[str, Any]] = []
    sonuc_kutusu: dict[str, Any] = {"bitti": False, "cikti": "", "hata": "", "basarili": False}
    satir_listesi = kod.splitlines()

    with _GOMULU_KILIT:
        with tempfile.TemporaryDirectory(prefix="pyss_trace_") as gecici_dizin:
            eski_cwd = os.getcwd()
            orig_open = builtins.open
            orig_input = builtins.input
            stdout_buf = io.StringIO()
            stdin_satirlari = iter(girdiler.splitlines())

            def _iz_input(prompt: Any = "") -> str:
                if prompt:
                    stdout_buf.write(str(prompt))
                try:
                    deger = next(stdin_satirlari)
                except StopIteration as exc:
                    raise EOFError("input() için girdi satırı kalmadı.") from exc
                stdout_buf.write(deger + "\n")
                return deger

            def _degiskenleri_ozetle(yerel: dict[str, Any]) -> dict[str, str]:
                ozet: dict[str, str] = {}
                for k, v in yerel.items():
                    if k.startswith("__") or callable(v) or isinstance(v, type(os)):
                        continue
                    try:
                        metin = repr(v)
                    except Exception:
                        metin = f"<{type(v).__name__}>"
                    if len(metin) > 80:
                        metin = metin[:77] + "..."
                    ozet[k] = metin
                return ozet

            def _izleyici(frame: Any, event: str, arg: Any) -> Any:
                if frame.f_code.co_filename != "kodun.py":
                    return None
                if event in {"line", "return"}:
                    if len(adimlar) >= max_adim:
                        return None
                    satir_no = frame.f_lineno
                    satir_metni = (
                        satir_listesi[satir_no - 1]
                        if 1 <= satir_no <= len(satir_listesi)
                        else ""
                    )
                    adimlar.append(
                        {
                            "adim": len(adimlar) + 1,
                            "satir": satir_no,
                            "kod": satir_metni.strip(),
                            "degiskenler": _degiskenleri_ozetle(frame.f_locals),
                            "cikti": _ciktiyi_kirp(stdout_buf.getvalue()),
                        }
                    )
                return _izleyici

            def _hedef() -> None:
                try:
                    os.chdir(gecici_dizin)
                    builtins.open = _guvenli_open_olustur(gecici_dizin, orig_open)
                    builtins.input = _iz_input
                    ns: dict[str, Any] = {"__name__": "__main__"}
                    derli = compile(kod, "kodun.py", "exec")
                    with redirect_stdout(stdout_buf):
                        sys.settrace(_izleyici)
                        try:
                            exec(derli, ns)
                        finally:
                            sys.settrace(None)
                    sonuc_kutusu["basarili"] = True
                except Exception:
                    sys.settrace(None)
                    tb = traceback.format_exc().splitlines()
                    filtreli = [s for s in tb if "kod_calistirici.py" not in s]
                    sonuc_kutusu["hata"] = "\n".join(filtreli)
                    sonuc_kutusu["basarili"] = False
                finally:
                    sys.settrace(None)
                    builtins.open = orig_open
                    builtins.input = orig_input
                    try:
                        os.chdir(eski_cwd)
                    except OSError:
                        pass
                    sonuc_kutusu["cikti"] = _ciktiyi_kirp(stdout_buf.getvalue())
                    sonuc_kutusu["bitti"] = True

            t = threading.Thread(target=_hedef, daemon=True)
            t.start()
            t.join(timeout=ZAMAN_ASIMI_SN)

            if not sonuc_kutusu["bitti"]:
                builtins.open = orig_open
                builtins.input = orig_input
                try:
                    os.chdir(eski_cwd)
                except OSError:
                    pass
                hata_mesaji = "TimeoutError: Adım adım izleme 3 saniyeden uzun sürdü."
                return {
                    "basarili": False,
                    "adimlar": adimlar,
                    "cikti": _ciktiyi_kirp(stdout_buf.getvalue()),
                    "hata": hata_mesaji,
                    "hata_rehberi": hatayi_yorumla(hata_mesaji),
                }

    if not sonuc_kutusu["basarili"]:
        return {
            "basarili": False,
            "adimlar": adimlar,
            "cikti": sonuc_kutusu["cikti"],
            "hata": sonuc_kutusu["hata"],
            "hata_rehberi": hatayi_yorumla(sonuc_kutusu["hata"]),
        }
    return {
        "basarili": True,
        "adimlar": adimlar,
        "cikti": sonuc_kutusu["cikti"],
        "hata": "",
        "hata_rehberi": None,
    }
