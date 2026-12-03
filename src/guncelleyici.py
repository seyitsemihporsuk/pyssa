"""Pyss uygulama ici (OTA) guncelleme kontrol ve guvenli indirme modulu."""

from __future__ import annotations

import json
import shutil
import ssl
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

try:
    import certifi
except ImportError:
    certifi = None  # type: ignore[assignment]

VARSAYILAN_KAYNAK_URL = "https://raw.githubusercontent.com/seyitsemihporsuk/pyssa/main"
VARSAYILAN_SURUM = "1.5.0"
ISTEK_ZAMAN_ASIMI_SN = 8.0

IZINLI_ONEKLER = ("data/", "src/web/")
YASAKLI_DOSYALAR = {"data/ilerleme.json", "data/surum.json"}


def surum_demeti(surum_metni: str) -> tuple[int, ...]:
    """'1.5.2' gibi surum metnini karsilastirilabilir tam sayi demetine cevirir."""
    parcalar = []
    for bolum in str(surum_metni or "0").strip().lstrip("vV").split("."):
        rakamlar = "".join(ch for ch in bolum if ch.isdigit())
        parcalar.append(int(rakamlar) if rakamlar else 0)
    return tuple(parcalar) if parcalar else (0,)


def yerel_surum_oku(data_dizini: Path) -> dict[str, Any]:
    """Yerel data/surum.json bilgisini okur."""
    yol = data_dizini / "surum.json"
    if yol.is_file():
        try:
            with open(yol, "r", encoding="utf-8") as f:
                veri = json.load(f)
            if isinstance(veri, dict):
                return veri
        except (OSError, json.JSONDecodeError):
            pass
    return {
        "uygulama": "Pyss",
        "surum": VARSAYILAN_SURUM,
        "notlar": "",
        "kaynak_url": VARSAYILAN_KAYNAK_URL,
        "dosyalar": [],
    }


def _ssl_baglami_al() -> ssl.SSLContext | None:
    if certifi is not None:
        return ssl.create_default_context(cafile=certifi.where())
    return None


def _url_oku(url: str, zaman_asimi: float = ISTEK_ZAMAN_ASIMI_SN) -> bytes:
    """Verilen URL'den bayt icerigi indirir."""
    istek = urllib.request.Request(
        url,
        headers={"User-Agent": "Pyss-OTA-Updater/1.0", "Cache-Control": "no-cache"},
    )
    if url.startswith(("http://127.0.0.1", "http://localhost")):
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(istek, timeout=zaman_asimi) as yanit:
            return yanit.read()
    baglam = _ssl_baglami_al()
    with urllib.request.urlopen(istek, timeout=zaman_asimi, context=baglam) as yanit:
        return yanit.read()


def _guvenli_goreli_yol_mu(goreli_yol: str) -> bool:
    temiz = goreli_yol.replace("\\", "/").strip()
    if not temiz or temiz.startswith("/") or ".." in temiz.split("/"):
        return False
    if temiz in YASAKLI_DOSYALAR:
        return False
    return any(temiz.startswith(onek) for onek in IZINLI_ONEKLER)


def guncelleme_kontrol_et(
    data_dizini: Path,
    kaynak_url: str | None = None,
) -> dict[str, Any]:
    """GitHub (veya ozel kaynak) uzerindeki surum.json ile yerel surumu karsilastirir."""
    yerel = yerel_surum_oku(data_dizini)
    mevcut_surum = str(yerel.get("surum", VARSAYILAN_SURUM))
    taban = (kaynak_url or yerel.get("kaynak_url") or VARSAYILAN_KAYNAK_URL).rstrip("/")
    hedef_url = f"{taban}/data/surum.json"

    try:
        ham = _url_oku(hedef_url)
        uzak = json.loads(ham.decode("utf-8"))
        if not isinstance(uzak, dict) or "surum" not in uzak:
            raise ValueError("Geçersiz sürüm dosyası biçimi.")
    except urllib.error.HTTPError as exc:
        mesaj = (
            "GitHub deposunda data/surum.json henüz bulunamadı (HTTP 404). Önce dosyaları GitHub'a göndermelisin."
            if exc.code == 404
            else f"GitHub sunucusu HTTP {exc.code} hatası döndürdü."
        )
        return {
            "basarili": False,
            "guncelleme_var": False,
            "mevcut_surum": mevcut_surum,
            "yeni_surum": mevcut_surum,
            "notlar": "",
            "mesaj": mesaj,
        }
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return {
            "basarili": False,
            "guncelleme_var": False,
            "mevcut_surum": mevcut_surum,
            "yeni_surum": mevcut_surum,
            "notlar": "",
            "mesaj": f"İnternet bağlantısı yok veya GitHub'a ulaşılamadı ({exc}). Çevrimdışı devam edebilirsin.",
        }
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return {
            "basarili": False,
            "guncelleme_var": False,
            "mevcut_surum": mevcut_surum,
            "yeni_surum": mevcut_surum,
            "notlar": "",
            "mesaj": "Uzak sürüm bilgisi okunamadı. GitHub deposunda data/surum.json dosyasının güncel olduğundan emin ol.",
        }

    yeni_surum = str(uzak.get("surum", mevcut_surum))
    guncelleme_var = surum_demeti(yeni_surum) > surum_demeti(mevcut_surum)
    dosyalar = [d for d in uzak.get("dosyalar", []) if _guvenli_goreli_yol_mu(str(d))]

    return {
        "basarili": True,
        "guncelleme_var": guncelleme_var,
        "mevcut_surum": mevcut_surum,
        "yeni_surum": yeni_surum,
        "notlar": str(uzak.get("notlar", "")),
        "dosya_sayisi": len(dosyalar),
        "mesaj": (
            f"Yeni sürüm hazır: v{yeni_surum}!"
            if guncelleme_var
            else f"Pyss zaten en güncel sürümde (v{mevcut_surum})."
        ),
    }


def guncelleme_uygula(
    data_dizini: Path,
    web_dizini: Path,
    kaynak_url: str | None = None,
) -> dict[str, Any]:
    """Tum guncel dosyalari gecici klasore indirip dogruladiktan sonra atomik olarak uygular."""
    yerel = yerel_surum_oku(data_dizini)
    mevcut_surum = str(yerel.get("surum", VARSAYILAN_SURUM))
    taban = (kaynak_url or yerel.get("kaynak_url") or VARSAYILAN_KAYNAK_URL).rstrip("/")

    try:
        uzak_ham = _url_oku(f"{taban}/data/surum.json")
        uzak = json.loads(uzak_ham.decode("utf-8"))
        if not isinstance(uzak, dict) or "surum" not in uzak:
            raise ValueError("Geçersiz surum.json")
    except Exception:
        return {
            "basarili": False,
            "mevcut_surum": mevcut_surum,
            "yeni_surum": mevcut_surum,
            "guncellenen_dosyalar": [],
            "mesaj": "Güncelleme bilgisi indirilemedi. İnternet bağlantını kontrol edip tekrar dene.",
        }

    dosya_listesi = [
        str(d).replace("\\", "/")
        for d in uzak.get("dosyalar", [])
        if _guvenli_goreli_yol_mu(str(d))
    ]
    if not dosya_listesi:
        return {
            "basarili": False,
            "mevcut_surum": mevcut_surum,
            "yeni_surum": mevcut_surum,
            "guncellenen_dosyalar": [],
            "mesaj": "Güncellenecek geçerli dosya listesi bulunamadı.",
        }

    with tempfile.TemporaryDirectory(prefix="pyss_ota_") as gecici:
        gecici_kok = Path(gecici)
        indirilenler: list[tuple[str, Path]] = []

        # 1. Asama: Tum dosyalari gecici klasore indir ve dogrula
        for goreli in dosya_listesi:
            try:
                icerik = _url_oku(f"{taban}/{goreli}")
                if not icerik:
                    raise ValueError(f"Boş dosya: {goreli}")
                if goreli.endswith(".json"):
                    json.loads(icerik.decode("utf-8"))
            except Exception as exc:
                return {
                    "basarili": False,
                    "mevcut_surum": mevcut_surum,
                    "yeni_surum": mevcut_surum,
                    "guncellenen_dosyalar": [],
                    "mesaj": f"'{goreli}' indirilirken hata oluştu, mevcut dosyalar korundu ({exc}).",
                }

            gecici_yol = gecici_kok / goreli
            gecici_yol.parent.mkdir(parents=True, exist_ok=True)
            gecici_yol.write_bytes(icerik)
            indirilenler.append((goreli, gecici_yol))

        # 2. Asama: Dogrulanan dosyalari hedef data/ ve web/ klasorlerine kopyala
        data_dizini.mkdir(parents=True, exist_ok=True)
        web_dizini.mkdir(parents=True, exist_ok=True)
        guncellenenler: list[str] = []

        for goreli, gecici_yol in indirilenler:
            if goreli.startswith("data/"):
                hedef = data_dizini / goreli[len("data/") :]
            elif goreli.startswith("src/web/"):
                hedef = web_dizini / goreli[len("src/web/") :]
            else:
                continue
            hedef.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(gecici_yol, hedef)
            guncellenenler.append(goreli)

        # Yeni surum.json dosyasini kaydet
        if kaynak_url:
            uzak["kaynak_url"] = kaynak_url
        with open(data_dizini / "surum.json", "w", encoding="utf-8") as f:
            json.dump(uzak, f, ensure_ascii=False, indent=2)

    yeni_surum = str(uzak.get("surum", mevcut_surum))
    return {
        "basarili": True,
        "mevcut_surum": mevcut_surum,
        "yeni_surum": yeni_surum,
        "notlar": str(uzak.get("notlar", "")),
        "guncellenen_dosyalar": guncellenenler,
        "mesaj": f"Pyss v{yeni_surum} sürümüne güncellendi ({len(guncellenenler)} dosya)!",
    }
