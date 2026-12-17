"""Pyss - Sifirdan Python Ogrenme Web Uygulamasi sunucusu."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import random
import re
import secrets
import sys
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SRC_DIZINI = Path(__file__).resolve().parent
PROJE_KOKU = SRC_DIZINI.parent
DATA_DIZINI = PROJE_KOKU / "data"
WEB_DIZINI = SRC_DIZINI / "web"

if str(SRC_DIZINI) not in sys.path:
    sys.path.insert(0, str(SRC_DIZINI))

from guncelleyici import (  # noqa: E402
    guncelleme_kontrol_et,
    guncelleme_uygula,
    yerel_surum_oku,
)
from ilerleme import IlerlemeYoneticisi, varsayilan_ilerleme  # noqa: E402
from kod_calistirici import gorevi_kontrol_et, kodu_adim_adim_izle, kodu_calistir  # noqa: E402

CLIENT_ID_DESENI = re.compile(r"^[A-Za-z0-9_-]{6,48}$")
MAX_ISTEK_BOYUTU = 64 * 1024  # 64 KB
MAX_KOD_UZUNLUGU = 32 * 1024  # 32 KB


def _str_dogrula(
    govde: dict[str, Any],
    anahtar: str,
    varsayilan: str = "",
    max_uzunluk: int = MAX_KOD_UZUNLUGU,
) -> tuple[str | None, str | None]:
    """Alani metin (str) ve uzunluk olarak dogrular."""
    deger = govde.get(anahtar, varsayilan)
    if deger is None:
        return varsayilan, None
    if not isinstance(deger, str):
        return None, f"'{anahtar}' alanı metin (str) olmalıdır."
    if len(deger) > max_uzunluk:
        return None, f"'{anahtar}' alanı en fazla {max_uzunluk} karakter olabilir."
    return deger, None


def _int_dogrula(
    govde: dict[str, Any],
    anahtar: str,
    varsayilan: int = 0,
    min_deger: int = 0,
    max_deger: int = 1_000_000,
) -> tuple[int | None, str | None]:
    """Alani tam sayi (int, bool haric) ve aralik olarak dogrular."""
    deger = govde.get(anahtar, varsayilan)
    if isinstance(deger, bool) or not isinstance(deger, int):
        return None, f"'{anahtar}' alanı geçerli bir tam sayı olmalıdır."
    if deger < min_deger or deger > max_deger:
        return None, f"'{anahtar}' alanı {min_deger} ile {max_deger} arasında olmalıdır."
    return deger, None


def dersleri_yukle(dersler_yolu: Path) -> list[dict[str, Any]]:
    """data/dersler.json icindeki mufredati yukler."""
    with open(dersler_yolu, "r", encoding="utf-8") as dosya:
        veri = json.load(dosya)
    return veri.get("dersler", [])


def oyunlari_yukle(oyunlar_yolu: Path) -> list[dict[str, Any]]:
    """data/oyunlar.json icindeki Boss oyun projelerini yukler."""
    if not oyunlar_yolu.exists():
        return []
    with open(oyunlar_yolu, "r", encoding="utf-8") as dosya:
        veri = json.load(dosya)
    return veri.get("oyunlar", [])


def buglari_yukle(yol: Path) -> list[dict[str, Any]]:
    """data/bug_avi.json icindeki Bug Avi gorevlerini yukler."""
    if not yol.exists():
        return []
    with open(yol, "r", encoding="utf-8") as dosya:
        veri = json.load(dosya)
    if isinstance(veri, list):
        return veri
    return veri.get("buglar", [])


def hizli_basvuru_yukle(yol: Path) -> list[dict[str, Any]]:
    """data/hizli_basvuru.json icindeki hizli basvuru kartlarini yukler."""
    if not yol.exists():
        return []
    with open(yol, "r", encoding="utf-8") as dosya:
        veri = json.load(dosya)
    if isinstance(veri, list):
        return veri
    for anahtar in ("kartlar", "kategoriler", "hizli_basvuru", "konular"):
        if anahtar in veri and isinstance(veri[anahtar], list):
            return veri[anahtar]
    return []


def ders_ozeti_hazirla(ders: dict[str, Any]) -> dict[str, Any]:
    """Quiz cevap anahtarini gizleyerek istemciye gonderilecek ders verisini hazirlar."""
    temiz_quiz = [
        {
            "id": soru["id"],
            "soru": soru["soru"],
            "secenekler": soru["secenekler"],
        }
        for soru in ders.get("quiz", [])
    ]
    gorev = ders.get("gorev", {})
    temiz_gorev = {
        "baslik": gorev.get("baslik", ""),
        "aciklama": gorev.get("aciklama", ""),
        "baslangic_kodu": gorev.get("baslangic_kodu", ""),
        "ipuclari": gorev.get("ipuclari", []),
    }
    return {
        "id": ders["id"],
        "sira": ders["sira"],
        "baslik": ders["baslik"],
        "alt_baslik": ders["alt_baslik"],
        "sure_dk": ders["sure_dk"],
        "zorluk": ders["zorluk"],
        "gorev_xp": ders["gorev_xp"],
        "quiz_xp": ders["quiz_xp"],
        "kazanimlar": ders.get("kazanimlar", []),
        "anlatim": ders["anlatim"],
        "sik_hatalar": ders.get("sik_hatalar", []),
        "gercek_hayat": ders.get("gercek_hayat", ""),
        "ornek_kod": ders["ornek_kod"],
        "gorev": temiz_gorev,
        "quiz": temiz_quiz,
    }


def oyun_ozeti_hazirla(oyun: dict[str, Any]) -> dict[str, Any]:
    """Ornek cozumu gizleyerek istemciye gonderilecek Boss oyun verisini hazirlar."""
    gorev = oyun.get("gorev", {})
    return {
        "id": oyun["id"],
        "sira": oyun["sira"],
        "boss_adi": oyun["boss_adi"],
        "boss_ikon": oyun["boss_ikon"],
        "baslik": oyun["baslik"],
        "alt_baslik": oyun["alt_baslik"],
        "zorluk": oyun["zorluk"],
        "xp_odulu": oyun["xp_odulu"],
        "max_hp": oyun["max_hp"],
        "etiketler": oyun.get("etiketler", []),
        "hikaye": oyun["hikaye"],
        "hedefler": oyun.get("hedefler", []),
        "gorev": {
            "baslik": gorev.get("baslik", ""),
            "aciklama": gorev.get("aciklama", ""),
            "baslangic_kodu": gorev.get("baslangic_kodu", ""),
            "ipuclari": gorev.get("ipuclari", []),
        },
    }


def bug_ozeti_hazirla(bug: dict[str, Any]) -> dict[str, Any]:
    """Ornek cozumu gizleyerek istemciye gonderilecek Bug Avi gorev verisini hazirlar."""
    gorev = bug.get("gorev", {})
    ozet = {k: v for k, v in bug.items() if k not in {"ornek_cozum", "gorev"}}
    ozet["gorev"] = {
        "baslik": gorev.get("baslik", ""),
        "aciklama": gorev.get("aciklama", ""),
        "baslangic_kodu": gorev.get("baslangic_kodu", ""),
        "ipuclari": gorev.get("ipuclari", []),
    }
    return ozet


def sunucu_olustur(
    host: str = "127.0.0.1",
    port: int = 8000,
    data_dizini: Path | None = None,
    web_dizini: Path | None = None,
    sunucu_modu: bool | None = None,
) -> ThreadingHTTPServer:
    """Pyss HTTP sunucusunu hazirlar ve dondurur."""
    aktif_data = data_dizini or DATA_DIZINI
    aktif_web = web_dizini or WEB_DIZINI
    profiller_dizini = aktif_data / "profiles"
    if sunucu_modu is None:
        aktif_sunucu_modu = os.environ.get("PYSS_EMBEDDED") != "1" and (
            bool(os.environ.get("PORT")) or host not in {"127.0.0.1", "localhost"}
        )
    else:
        aktif_sunucu_modu = bool(sunucu_modu)
    kod_calistirma_engelli = (
        aktif_sunucu_modu and os.environ.get("PYSS_ISOLATED_SANDBOX") != "1"
    )

    dersler: list[dict[str, Any]] = []
    oyunlar: list[dict[str, Any]] = []
    buglar: list[dict[str, Any]] = []
    hizli_basvuru: list[dict[str, Any]] = []
    ders_haritasi: dict[str, dict[str, Any]] = {}
    oyun_haritasi: dict[str, dict[str, Any]] = {}
    bug_haritasi: dict[str, dict[str, Any]] = {}
    soru_haritasi: dict[str, dict[str, Any]] = {}
    hiz_oturumlari: dict[str, dict[str, Any]] = {}
    hiz_kilidi = threading.Lock()

    varsayilan_yonetici = IlerlemeYoneticisi(
        aktif_data / "ilerleme.json",
        toplam_ders_sayisi=0,
        toplam_oyun_sayisi=0,
        toplam_bug_sayisi=0,
    )

    def icerikleri_yenile() -> None:
        yeni_dersler = dersleri_yukle(aktif_data / "dersler.json")
        yeni_oyunlar = oyunlari_yukle(aktif_data / "oyunlar.json")
        bug_yolu = aktif_data / "bug_avi.json"
        if not bug_yolu.exists() and (aktif_data / "buglar.json").exists():
            bug_yolu = aktif_data / "buglar.json"
        yeni_buglar = buglari_yukle(bug_yolu)
        yeni_rehber = hizli_basvuru_yukle(aktif_data / "hizli_basvuru.json")

        dersler[:] = yeni_dersler
        oyunlar[:] = yeni_oyunlar
        buglar[:] = yeni_buglar
        hizli_basvuru[:] = yeni_rehber

        ders_haritasi.clear()
        ders_haritasi.update({d["id"]: d for d in dersler})
        oyun_haritasi.clear()
        oyun_haritasi.update({o["id"]: o for o in oyunlar})
        bug_haritasi.clear()
        bug_haritasi.update({b["id"]: b for b in buglar})
        soru_haritasi.clear()
        for ders in dersler:
            for soru in ders.get("quiz", []):
                soru_haritasi[soru["id"]] = soru

        varsayilan_yonetici.toplam_ders_sayisi = len(dersler)
        varsayilan_yonetici.toplam_oyun_sayisi = len(oyunlar)
        varsayilan_yonetici.toplam_bug_sayisi = len(buglar)

    icerikleri_yenile()

    def yonetici_al(
        client_id: str | None,
        yerel_tarih: str | None = None,
    ) -> IlerlemeYoneticisi:
        """Istekte X-Pyss-Client basligi varsa o cihaza ozel profil yoneticisi dondurur."""
        if client_id and CLIENT_ID_DESENI.match(client_id):
            hedef = profiller_dizini / f"{client_id}.json"
            return IlerlemeYoneticisi(
                hedef,
                toplam_ders_sayisi=len(dersler),
                toplam_oyun_sayisi=len(oyunlar),
                toplam_bug_sayisi=len(buglar),
                yerel_tarih=yerel_tarih,
            )
        return IlerlemeYoneticisi(
            aktif_data / "ilerleme.json",
            toplam_ders_sayisi=len(dersler),
            toplam_oyun_sayisi=len(oyunlar),
            toplam_bug_sayisi=len(buglar),
            yerel_tarih=yerel_tarih,
        )

    class PyssHandler(BaseHTTPRequestHandler):
        """Statik web dosyalarini ve Pyss JSON API isteklerini karsilar."""

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _aktif_yonetici(self) -> IlerlemeYoneticisi:
            client_id = (self.headers.get("X-Pyss-Client") or "").strip()
            yerel_tarih = (self.headers.get("X-Pyss-Date") or "").strip() or None
            return yonetici_al(client_id, yerel_tarih=yerel_tarih)

        def do_GET(self) -> None:
            yol = urlparse(self.path).path

            if yol == "/api/state":
                yonetici = self._aktif_yonetici()
                surum_bilgi = yerel_surum_oku(aktif_data)
                self._json_gonder(
                    {
                        "uygulama": "Pyss",
                        "surum": surum_bilgi.get("surum", "1.5.0"),
                        "sunucu_modu": aktif_sunucu_modu,
                        "dersler": [ders_ozeti_hazirla(d) for d in dersler],
                        "oyunlar": [oyun_ozeti_hazirla(o) for o in oyunlar],
                        "buglar": [bug_ozeti_hazirla(b) for b in buglar],
                        "hizli_basvuru": hizli_basvuru,
                        "ilerleme": yonetici.ozet_olustur(),
                    }
                )
                return

            if yol == "/api/health":
                self._json_gonder({"durum": "ok", "uygulama": "Pyss"})
                return

            if yol == "/api/export-progress":
                yonetici = self._aktif_yonetici()
                self._json_gonder(
                    {
                        "uygulama": "Pyss",
                        "surum": yerel_surum_oku(aktif_data).get("surum", "1.8.0"),
                        "ilerleme": yonetici.yukle(),
                    }
                )
                return

            if yol == "/api/check-update":
                self._json_gonder(guncelleme_kontrol_et(aktif_data))
                return

            if yol == "/api/speed-questions":
                havuz = []
                for ders in dersler:
                    for soru in ders.get("quiz", []):
                        havuz.append(
                            {
                                "id": soru["id"],
                                "ders_baslik": ders["baslik"],
                                "soru": soru["soru"],
                                "secenekler": soru["secenekler"],
                            }
                        )
                random.shuffle(havuz)
                secilenler = havuz[:30]
                oturum_id = secrets.token_hex(16)
                with hiz_kilidi:
                    if len(hiz_oturumlari) > 200:
                        hiz_oturumlari.clear()
                    hiz_oturumlari[oturum_id] = {
                        "soru_idleri": {s["id"] for s in secilenler},
                        "cevaplanan": set(),
                        "dogru": 0,
                        "yanlis": 0,
                        "seri": 0,
                        "en_iyi_seri": 0,
                        "skor": 0,
                        "bitti": False,
                    }
                self._json_gonder(
                    {
                        "oturum_id": oturum_id,
                        "sorular": secilenler,
                        "toplam_havuz": len(havuz),
                    }
                )
                return

            self._statik_dosya_gonder(yol)

        def do_POST(self) -> None:
            yol = urlparse(self.path).path
            govde = self._json_oku()
            if govde is None:
                return

            yonetici = self._aktif_yonetici()

            if yol in {"/api/sync", "/api/import-progress"}:
                # Yedekten veya disa aktarilan dosyadan ilerlemeyi dogrulayip geri yukler
                yedek = govde.get("ilerleme")
                if not isinstance(yedek, dict):
                    self._json_gonder(
                        {"hata": "'ilerleme' alanı sözlük (dict) olmalıdır."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                mevcut = yonetici.yukle()
                yedek_xp, xp_hata = _int_dogrula(yedek, "xp", varsayilan=0, min_deger=0, max_deger=50_000)
                if xp_hata or yedek_xp is None:
                    self._json_gonder({"hata": xp_hata or "Geçersiz XP değeri."}, HTTPStatus.BAD_REQUEST)
                    return
                zorla_ice_aktar = yol == "/api/import-progress"
                if zorla_ice_aktar or yedek_xp > int(mevcut.get("xp", 0)):
                    temiz = varsayilan_ilerleme()
                    gecerli_dersler = set(ders_haritasi.keys())
                    gecerli_oyunlar = set(oyun_haritasi.keys())
                    gecerli_buglar = set(bug_haritasi.keys())
                    gecerli_hedefler = gecerli_dersler | gecerli_oyunlar | gecerli_buglar

                    def _filtreli_liste(anahtar: str, izinli: set[str]) -> list[str]:
                        ham = yedek.get(anahtar, [])
                        if not isinstance(ham, list):
                            return []
                        return list(dict.fromkeys(x for x in ham if isinstance(x, str) and x in izinli))

                    temiz["tamamlanan_gorevler"] = _filtreli_liste("tamamlanan_gorevler", gecerli_dersler)
                    temiz["tamamlanan_quizler"] = _filtreli_liste("tamamlanan_quizler", gecerli_dersler)
                    temiz["tamamlanan_dersler"] = [
                        d for d in temiz["tamamlanan_gorevler"] if d in set(temiz["tamamlanan_quizler"])
                    ]
                    temiz["tamamlanan_oyunlar"] = _filtreli_liste("tamamlanan_oyunlar", gecerli_oyunlar)
                    temiz["tamamlanan_buglar"] = _filtreli_liste("tamamlanan_buglar", gecerli_buglar)

                    hiz_oyun = min(50, max(0, int(yedek.get("hiz_oyun_sayisi", 0)))) if isinstance(yedek.get("hiz_oyun_sayisi", 0), int) and not isinstance(yedek.get("hiz_oyun_sayisi", 0), bool) else 0
                    hiz_rekor = min(15_000, max(0, int(yedek.get("hiz_rekor_skor", 0)))) if isinstance(yedek.get("hiz_rekor_skor", 0), int) and not isinstance(yedek.get("hiz_rekor_skor", 0), bool) else 0
                    hiz_seri = min(30, max(0, int(yedek.get("hiz_en_iyi_seri", 0)))) if isinstance(yedek.get("hiz_en_iyi_seri", 0), int) and not isinstance(yedek.get("hiz_en_iyi_seri", 0), bool) else 0
                    temiz["hiz_oyun_sayisi"] = hiz_oyun
                    temiz["hiz_rekor_skor"] = hiz_rekor
                    temiz["hiz_en_iyi_seri"] = hiz_seri

                    max_makul_xp = (
                        len(temiz["tamamlanan_gorevler"]) * 80
                        + len(temiz["tamamlanan_quizler"]) * 50
                        + len(temiz["tamamlanan_oyunlar"]) * 200
                        + len(temiz["tamamlanan_buglar"]) * 70
                        + hiz_oyun * 150
                        + 300
                    )
                    temiz["xp"] = min(yedek_xp, max_makul_xp)

                    ham_kodlar = yedek.get("kayitli_kodlar", {})
                    if isinstance(ham_kodlar, dict):
                        temiz["kayitli_kodlar"] = {
                            k: v[:8192]
                            for k, v in ham_kodlar.items()
                            if isinstance(k, str) and k in gecerli_hedefler and isinstance(v, str)
                        }

                    yonetici.geri_yukle(temiz)
                self._json_gonder({"ilerleme": yonetici.ozet_olustur()})
                return

            if yol in {"/api/run", "/api/trace", "/api/check", "/api/boss-check", "/api/bug-check"} and kod_calistirma_engelli:
                self._json_gonder(
                    {
                        "basarili": False,
                        "hata": "Sunucu tarafında kod çalıştırma güvenlik nedeniyle devre dışıdır. İzole konteyner (PYSS_ISOLATED_SANDBOX=1) veya yerel modda çalıştırın.",
                    },
                    HTTPStatus.FORBIDDEN,
                )
                return

            if yol == "/api/trace":
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                girdiler, girdi_hata = _str_dogrula(govde, "girdiler", "", max_uzunluk=4096)
                if kod_hata or girdi_hata or kod is None or girdiler is None:
                    self._json_gonder({"hata": kod_hata or girdi_hata}, HTTPStatus.BAD_REQUEST)
                    return
                sonuc = kodu_adim_adim_izle(kod, girdiler=girdiler)
                self._json_gonder(sonuc)
                return

            if yol == "/api/run":
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                girdiler, girdi_hata = _str_dogrula(govde, "girdiler", "", max_uzunluk=4096)
                if kod_hata or girdi_hata or kod is None or girdiler is None:
                    self._json_gonder({"hata": kod_hata or girdi_hata}, HTTPStatus.BAD_REQUEST)
                    return
                hedef_id = (
                    govde.get("ders_id") or govde.get("oyun_id") or govde.get("bug_id")
                )
                if hedef_id is not None and not isinstance(hedef_id, str):
                    self._json_gonder({"hata": "Hedef kimliği metin olmalıdır."}, HTTPStatus.BAD_REQUEST)
                    return
                sonuc = kodu_calistir(kod, girdiler=girdiler)
                if hedef_id and (
                    hedef_id in ders_haritasi
                    or hedef_id in oyun_haritasi
                    or hedef_id in bug_haritasi
                ):
                    yonetici.kod_taslagi_kaydet(hedef_id, kod)
                    if not sonuc["basarili"]:
                        yonetici.hatali_deneme_kaydet(hedef_id)
                self._json_gonder(sonuc)
                return

            if yol == "/api/check":
                ders_id, id_hata = _str_dogrula(govde, "ders_id", "", max_uzunluk=64)
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                if id_hata or kod_hata or ders_id is None or kod is None:
                    self._json_gonder({"hata": id_hata or kod_hata}, HTTPStatus.BAD_REQUEST)
                    return
                ders = ders_haritasi.get(ders_id)
                if not ders:
                    self._json_gonder(
                        {"hata": "Geçersiz ders kimliği."},
                        HTTPStatus.NOT_FOUND,
                    )
                    return

                sonuc = gorevi_kontrol_et(kod, ders)
                if sonuc["gecti"]:
                    odul = yonetici.gorev_tamamla(
                        ders_id,
                        int(ders.get("gorev_xp", 50)),
                        kod,
                    )
                    sonuc.update(odul)
                else:
                    yonetici.kod_taslagi_kaydet(ders_id, kod)
                    if not sonuc["basarili"]:
                        yonetici.hatali_deneme_kaydet(ders_id)
                    else:
                        yonetici.kombo_sifirla()
                    sonuc["kazanilan_xp"] = 0
                    sonuc["kombo_bonusu"] = 0
                    sonuc["yeni_rozetler"] = []
                    sonuc["yeni_gunluk_oduller"] = []
                    sonuc["ilerleme"] = yonetici.ozet_olustur()

                self._json_gonder(sonuc)
                return

            if yol == "/api/boss-check":
                oyun_id, id_hata = _str_dogrula(govde, "oyun_id", "", max_uzunluk=64)
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                if id_hata or kod_hata or oyun_id is None or kod is None:
                    self._json_gonder({"hata": id_hata or kod_hata}, HTTPStatus.BAD_REQUEST)
                    return
                oyun = oyun_haritasi.get(oyun_id)
                if not oyun:
                    self._json_gonder(
                        {"hata": "Geçersiz oyun kimliği."},
                        HTTPStatus.NOT_FOUND,
                    )
                    return

                sonuc = gorevi_kontrol_et(kod, oyun)
                max_hp = int(oyun.get("max_hp", 100))
                detaylar = sonuc.get("detaylar", [])

                if sonuc["gecti"]:
                    verilen_hasar = max_hp
                    kalan_hp = 0
                    sonuc["mesaj"] = (
                        f"BOOM! {oyun['boss_adi']} yenildi! "
                        f"({verilen_hasar} kritik hasar)"
                    )
                    odul = yonetici.oyun_tamamla(
                        oyun_id,
                        int(oyun.get("xp_odulu", 150)),
                        kod,
                    )
                    sonuc.update(odul)
                else:
                    if sonuc["basarili"] and detaylar:
                        gecen = sum(1 for d in detaylar if d.get("gecti"))
                        verilen_hasar = int(max_hp * (gecen / len(detaylar)))
                        kalan_hp = max(1, max_hp - verilen_hasar)
                        sonuc["mesaj"] = (
                            f"{oyun['boss_adi']} {verilen_hasar} hasar aldı ama hâlâ ayakta "
                            f"({kalan_hp}/{max_hp} HP)! Kalan kuralları tamamlayıp bitirici vuruşu yap."
                        )
                        yonetici.kombo_sifirla()
                    else:
                        verilen_hasar = 0
                        kalan_hp = max_hp
                        yonetici.hatali_deneme_kaydet(oyun_id)
                    yonetici.kod_taslagi_kaydet(oyun_id, kod)
                    sonuc["kazanilan_xp"] = 0
                    sonuc["kombo_bonusu"] = 0
                    sonuc["yeni_rozetler"] = []
                    sonuc["yeni_gunluk_oduller"] = []
                    sonuc["ilerleme"] = yonetici.ozet_olustur()

                sonuc["max_hp"] = max_hp
                sonuc["verilen_hasar"] = verilen_hasar
                sonuc["kalan_hp"] = kalan_hp
                self._json_gonder(sonuc)
                return

            if yol == "/api/bug-check":
                bug_id, id_hata = _str_dogrula(govde, "bug_id", "", max_uzunluk=64)
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                if id_hata or kod_hata or bug_id is None or kod is None:
                    self._json_gonder({"hata": id_hata or kod_hata}, HTTPStatus.BAD_REQUEST)
                    return
                bug = bug_haritasi.get(bug_id)
                if not bug:
                    self._json_gonder(
                        {"hata": "Geçersiz Bug Avı kimliği."},
                        HTTPStatus.NOT_FOUND,
                    )
                    return

                sonuc = gorevi_kontrol_et(kod, bug)
                if sonuc["gecti"]:
                    sonuc["mesaj"] = "Harika! Bug başarıyla avlandı ve kod hatasız çalışıyor!"
                    odul = yonetici.bug_tamamla(
                        bug_id,
                        int(bug.get("xp_odulu", 50)),
                        kod,
                    )
                    sonuc.update(odul)
                else:
                    yonetici.kod_taslagi_kaydet(bug_id, kod)
                    if not sonuc["basarili"]:
                        yonetici.hatali_deneme_kaydet(bug_id)
                    else:
                        yonetici.kombo_sifirla()
                    sonuc["kazanilan_xp"] = 0
                    sonuc["kombo_bonusu"] = 0
                    sonuc["yeni_rozetler"] = []
                    sonuc["yeni_gunluk_oduller"] = []
                    sonuc["ilerleme"] = yonetici.ozet_olustur()

                self._json_gonder(sonuc)
                return

            if yol == "/api/quiz":
                ders_id, id_hata = _str_dogrula(govde, "ders_id", "", max_uzunluk=64)
                if id_hata or ders_id is None:
                    self._json_gonder({"hata": id_hata}, HTTPStatus.BAD_REQUEST)
                    return
                cevaplar = govde.get("cevaplar", {})
                if not isinstance(cevaplar, dict):
                    self._json_gonder(
                        {"hata": "'cevaplar' alanı sözlük (dict) olmalıdır."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return
                ders = ders_haritasi.get(ders_id)
                if not ders:
                    self._json_gonder(
                        {"hata": "Geçersiz ders kimliği."},
                        HTTPStatus.NOT_FOUND,
                    )
                    return

                soru_sonuclari = []
                dogru_sayisi = 0
                quiz_sorulari = ders.get("quiz", [])

                for soru in quiz_sorulari:
                    secilen = cevaplar.get(soru["id"])
                    dogru_mu = secilen == soru["dogru_indeks"]
                    if dogru_mu:
                        dogru_sayisi += 1
                    soru_sonuclari.append(
                        {
                            "id": soru["id"],
                            "dogru_mu": dogru_mu,
                            "dogru_indeks": soru["dogru_indeks"],
                            "aciklama": soru["aciklama"],
                        }
                    )

                toplam = len(quiz_sorulari)
                gecme_esigi = toplam if toplam <= 3 else max(1, (toplam * 5 + 6) // 7)
                gecti = toplam > 0 and dogru_sayisi >= gecme_esigi

                if dogru_sayisi == toplam and toplam > 0:
                    mesaj = f"Mükemmel! {toplam} sorunun tamamını doğru yanıtladın!"
                elif gecti:
                    mesaj = (
                        f"Tebrikler! {toplam} sorudan {dogru_sayisi} doğru ile quizi geçtin "
                        f"(geçme barajı: {gecme_esigi}/{toplam})."
                    )
                else:
                    mesaj = (
                        f"{toplam} sorudan {dogru_sayisi} tanesi doğru "
                        f"(geçmek için en az {gecme_esigi} doğru gerekir). "
                        "Açıklamalara bakıp tekrar deneyebilirsin."
                    )

                yanit: dict[str, Any] = {
                    "gecti": gecti,
                    "dogru_sayisi": dogru_sayisi,
                    "toplam_soru": toplam,
                    "gecme_esigi": gecme_esigi,
                    "sonuclar": soru_sonuclari,
                    "mesaj": mesaj,
                }

                if gecti:
                    odul = yonetici.quiz_tamamla(
                        ders_id,
                        int(ders.get("quiz_xp", 30)),
                    )
                    yanit.update(odul)
                    yanit["ilerleme"] = yonetici.tekrar_kaydet(ders_id, basarili_mi=True)
                else:
                    yonetici.kombo_sifirla()
                    yanit["kazanilan_xp"] = 0
                    yanit["kombo_bonusu"] = 0
                    yanit["yeni_rozetler"] = []
                    yanit["yeni_gunluk_oduller"] = []
                    yanit["ilerleme"] = yonetici.tekrar_kaydet(ders_id, basarili_mi=False)

                self._json_gonder(yanit)
                return

            if yol == "/api/speed-answer":
                oturum_id, h1 = _str_dogrula(govde, "oturum_id", "", max_uzunluk=64)
                soru_id, h2 = _str_dogrula(govde, "soru_id", "", max_uzunluk=64)
                secilen, h3 = _int_dogrula(govde, "secilen_indeks", -1, 0, 3)
                ilk_hata = h1 or h2 or h3
                if ilk_hata or not oturum_id or not soru_id or secilen is None:
                    self._json_gonder({"hata": ilk_hata or "Geçersiz hız yarışı cevabı."}, HTTPStatus.BAD_REQUEST)
                    return

                with hiz_kilidi:
                    oturum = hiz_oturumlari.get(oturum_id)
                    if not oturum or oturum["bitti"] or soru_id not in oturum["soru_idleri"]:
                        self._json_gonder({"hata": "Geçersiz veya sona ermiş hız yarışı oturumu."}, HTTPStatus.BAD_REQUEST)
                        return
                    if soru_id in oturum["cevaplanan"]:
                        self._json_gonder({"hata": "Bu soru zaten cevaplandı."}, HTTPStatus.BAD_REQUEST)
                        return
                    soru = soru_haritasi.get(soru_id)
                    if not soru:
                        self._json_gonder({"hata": "Soru bulunamadı."}, HTTPStatus.NOT_FOUND)
                        return

                    oturum["cevaplanan"].add(soru_id)
                    dogru_mu = secilen == soru["dogru_indeks"]
                    kazanilan_puan = 0
                    if dogru_mu:
                        oturum["dogru"] += 1
                        oturum["seri"] += 1
                        oturum["en_iyi_seri"] = max(oturum["en_iyi_seri"], oturum["seri"])
                        kazanilan_puan = 100 + (oturum["seri"] - 1) * 20
                        oturum["skor"] += kazanilan_puan
                    else:
                        oturum["yanlis"] += 1
                        oturum["seri"] = 0

                    yanit_hiz = {
                        "dogru_mu": dogru_mu,
                        "dogru_indeks": soru["dogru_indeks"],
                        "aciklama": soru["aciklama"],
                        "kazanilan_puan": kazanilan_puan,
                        "skor": oturum["skor"],
                        "dogru": oturum["dogru"],
                        "yanlis": oturum["yanlis"],
                        "seri": oturum["seri"],
                        "en_iyi_seri": oturum["en_iyi_seri"],
                    }

                self._json_gonder(yanit_hiz)
                return

            if yol == "/api/speed-finish":
                oturum_id, id_hata = _str_dogrula(govde, "oturum_id", "", max_uzunluk=64)
                if id_hata or not oturum_id:
                    self._json_gonder(
                        {"hata": id_hata or "Geçerli bir hız yarışı oturumu (oturum_id) gereklidir."},
                        HTTPStatus.BAD_REQUEST,
                    )
                    return

                with hiz_kilidi:
                    oturum = hiz_oturumlari.get(oturum_id)
                    if not oturum or oturum["bitti"]:
                        self._json_gonder(
                            {"hata": "Hız yarışı oturumu bulunamadı veya zaten tamamlandı."},
                            HTTPStatus.BAD_REQUEST,
                        )
                        return
                    oturum["bitti"] = True
                    dogru = oturum["dogru"]
                    yanlis = oturum["yanlis"]
                    skor = oturum["skor"]
                    en_iyi_seri = oturum["en_iyi_seri"]

                sonuc = yonetici.hiz_yarisi_kaydet(
                    dogru=dogru,
                    yanlis=yanlis,
                    skor=skor,
                    en_iyi_seri=en_iyi_seri,
                )
                self._json_gonder(sonuc)
                return

            if yol == "/api/save-code":
                hedef_id = (
                    govde.get("ders_id")
                    or govde.get("oyun_id")
                    or govde.get("bug_id")
                    or ""
                )
                if not isinstance(hedef_id, str):
                    self._json_gonder({"hata": "Hedef kimliği metin olmalıdır."}, HTTPStatus.BAD_REQUEST)
                    return
                kod, kod_hata = _str_dogrula(govde, "kod", "")
                if kod_hata or kod is None:
                    self._json_gonder({"hata": kod_hata}, HTTPStatus.BAD_REQUEST)
                    return
                if (
                    hedef_id in ders_haritasi
                    or hedef_id in oyun_haritasi
                    or hedef_id in bug_haritasi
                ):
                    yonetici.kod_taslagi_kaydet(hedef_id, kod)
                self._json_gonder({"kaydedildi": True})
                return

            if yol == "/api/apply-update":
                if aktif_sunucu_modu:
                    self._json_gonder(
                        {
                            "basarili": False,
                            "hata": "Uygulama içi güncelleme sunucu modunda devre dışıdır.",
                        },
                        HTTPStatus.FORBIDDEN,
                    )
                    return
                sonuc = guncelleme_uygula(aktif_data, aktif_web)
                if sonuc.get("basarili"):
                    icerikleri_yenile()
                self._json_gonder(sonuc)
                return

            if yol == "/api/reset":
                yeni_ilerleme = yonetici.sifirla()
                self._json_gonder({"ilerleme": yeni_ilerleme})
                return

            self._json_gonder({"hata": "Uç nokta bulunamadı."}, HTTPStatus.NOT_FOUND)

        def _json_oku(self) -> dict[str, Any] | None:
            try:
                uzunluk = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._json_gonder({"hata": "Geçersiz içerik uzunluğu."}, HTTPStatus.BAD_REQUEST)
                return None

            if uzunluk < 0:
                self._json_gonder({"hata": "Geçersiz içerik uzunluğu."}, HTTPStatus.BAD_REQUEST)
                return None
            if uzunluk > MAX_ISTEK_BOYUTU:
                self._json_gonder(
                    {"hata": f"İstek boyutu en fazla {MAX_ISTEK_BOYUTU // 1024} KB olabilir."},
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                )
                return None

            ham = self.rfile.read(uzunluk)
            if not ham:
                return {}
            try:
                veri = json.loads(ham.decode("utf-8"))
                if not isinstance(veri, dict):
                    raise ValueError("JSON nesnesi bekleniyor.")
                return veri
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                self._json_gonder({"hata": "Geçersiz JSON gövdesi."}, HTTPStatus.BAD_REQUEST)
                return None

        def _json_gonder(
            self,
            veri: dict[str, Any],
            durum: HTTPStatus = HTTPStatus.OK,
        ) -> None:
            icerik = json.dumps(veri, ensure_ascii=False).encode("utf-8")
            self.send_response(durum)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(icerik)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(icerik)

        def _statik_dosya_gonder(self, yol: str) -> None:
            if yol in {"", "/"}:
                hedef = aktif_web / "index.html"
            else:
                temiz_yol = yol.lstrip("/")
                hedef = (aktif_web / temiz_yol).resolve()
                if not str(hedef).startswith(str(aktif_web.resolve())):
                    self.send_error(HTTPStatus.FORBIDDEN, "Erişim engellendi")
                    return

            if not hedef.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Dosya bulunamadı")
                return

            if hedef.name == "manifest.json":
                mime_turu = "application/manifest+json; charset=utf-8"
            else:
                mime_turu, _ = mimetypes.guess_type(str(hedef))
                if not mime_turu:
                    mime_turu = "application/octet-stream"
                if mime_turu.startswith("text/") or mime_turu in {
                    "application/javascript",
                    "application/json",
                }:
                    mime_turu = f"{mime_turu}; charset=utf-8"

            icerik = hedef.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime_turu)
            self.send_header("Content-Length", str(len(icerik)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(icerik)

    return ThreadingHTTPServer((host, port), PyssHandler)


def main() -> None:
    """Komut satirindan veya bulut ortamindan Pyss web sunucusunu baslatir."""
    env_port = os.environ.get("PORT")
    varsayilan_port = int(env_port) if env_port and env_port.isdigit() else 8000
    varsayilan_host = os.environ.get("HOST") or ("0.0.0.0" if env_port else "127.0.0.1")

    ayristirici = argparse.ArgumentParser(description="Pyss Python Öğrenme Uygulaması")
    ayristirici.add_argument("--host", default=varsayilan_host, help="Dinlenecek adres")
    ayristirici.add_argument("--port", type=int, default=varsayilan_port, help="Dinlenecek port")
    argumanlar = ayristirici.parse_args()

    sunucu = sunucu_olustur(host=argumanlar.host, port=argumanlar.port)
    adres = f"http://{argumanlar.host}:{argumanlar.port}"
    print(f"🐍 Pyss başlatıldı! Adres: {adres}", flush=True)
    print("Durdurmak için Ctrl+C tuşlarına bas.", flush=True)
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nPyss kapatılıyor. Görüşmek üzere!", flush=True)
    finally:
        sunucu.server_close()


if __name__ == "__main__":
    main()
