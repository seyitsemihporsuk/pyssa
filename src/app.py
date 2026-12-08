"""Pyss - Sifirdan Python Ogrenme Web Uygulamasi sunucusu."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import random
import re
import sys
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
from kod_calistirici import gorevi_kontrol_et, kodu_calistir  # noqa: E402

CLIENT_ID_DESENI = re.compile(r"^[A-Za-z0-9_-]{6,48}$")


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
) -> ThreadingHTTPServer:
    """Pyss HTTP sunucusunu hazirlar ve dondurur."""
    aktif_data = data_dizini or DATA_DIZINI
    aktif_web = web_dizini or WEB_DIZINI
    profiller_dizini = aktif_data / "profiles"

    dersler: list[dict[str, Any]] = []
    oyunlar: list[dict[str, Any]] = []
    buglar: list[dict[str, Any]] = []
    hizli_basvuru: list[dict[str, Any]] = []
    ders_haritasi: dict[str, dict[str, Any]] = {}
    oyun_haritasi: dict[str, dict[str, Any]] = {}
    bug_haritasi: dict[str, dict[str, Any]] = {}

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

        varsayilan_yonetici.toplam_ders_sayisi = len(dersler)
        varsayilan_yonetici.toplam_oyun_sayisi = len(oyunlar)
        varsayilan_yonetici.toplam_bug_sayisi = len(buglar)

    icerikleri_yenile()

    def yonetici_al(client_id: str | None) -> IlerlemeYoneticisi:
        """Istekte X-Pyss-Client basligi varsa o cihaza ozel profil yoneticisi dondurur."""
        if client_id and CLIENT_ID_DESENI.match(client_id):
            hedef = profiller_dizini / f"{client_id}.json"
            return IlerlemeYoneticisi(
                hedef,
                toplam_ders_sayisi=len(dersler),
                toplam_oyun_sayisi=len(oyunlar),
                toplam_bug_sayisi=len(buglar),
            )
        return varsayilan_yonetici

    class PyssHandler(BaseHTTPRequestHandler):
        """Statik web dosyalarini ve Pyss JSON API isteklerini karsilar."""

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _aktif_yonetici(self) -> IlerlemeYoneticisi:
            client_id = (self.headers.get("X-Pyss-Client") or "").strip()
            return yonetici_al(client_id)

        def do_GET(self) -> None:
            yol = urlparse(self.path).path

            if yol == "/api/state":
                yonetici = self._aktif_yonetici()
                surum_bilgi = yerel_surum_oku(aktif_data)
                self._json_gonder(
                    {
                        "uygulama": "Pyss",
                        "surum": surum_bilgi.get("surum", "1.5.0"),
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
                                "dogru_indeks": soru["dogru_indeks"],
                                "aciklama": soru["aciklama"],
                            }
                        )
                random.shuffle(havuz)
                self._json_gonder({"sorular": havuz[:30], "toplam_havuz": len(havuz)})
                return

            self._statik_dosya_gonder(yol)

        def do_POST(self) -> None:
            yol = urlparse(self.path).path
            govde = self._json_oku()
            if govde is None:
                return

            yonetici = self._aktif_yonetici()

            if yol == "/api/sync":
                # Ucretsiz bulut sunucusu uyuduktan sonra telefondaki yedekten ilerlemeyi geri yukler
                yedek = govde.get("ilerleme")
                if isinstance(yedek, dict):
                    mevcut = yonetici.yukle()
                    yedek_xp = int(yedek.get("xp", 0) or 0)
                    if yedek_xp > int(mevcut.get("xp", 0)):
                        temiz = varsayilan_ilerleme()
                        for anahtar in temiz:
                            if anahtar in yedek and type(yedek[anahtar]) is type(temiz[anahtar]):
                                temiz[anahtar] = yedek[anahtar]
                        yonetici.geri_yukle(temiz)
                self._json_gonder({"ilerleme": yonetici.ozet_olustur()})
                return

            if yol == "/api/run":
                kod = str(govde.get("kod", ""))
                girdiler = str(govde.get("girdiler", ""))
                hedef_id = (
                    govde.get("ders_id") or govde.get("oyun_id") or govde.get("bug_id")
                )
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
                ders_id = str(govde.get("ders_id", ""))
                kod = str(govde.get("kod", ""))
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
                oyun_id = str(govde.get("oyun_id", ""))
                kod = str(govde.get("kod", ""))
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
                bug_id = str(govde.get("bug_id", ""))
                kod = str(govde.get("kod", ""))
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
                ders_id = str(govde.get("ders_id", ""))
                cevaplar = govde.get("cevaplar", {})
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
                else:
                    yonetici.kombo_sifirla()
                    yanit["kazanilan_xp"] = 0
                    yanit["kombo_bonusu"] = 0
                    yanit["yeni_rozetler"] = []
                    yanit["yeni_gunluk_oduller"] = []
                    yanit["ilerleme"] = yonetici.ozet_olustur()

                self._json_gonder(yanit)
                return

            if yol == "/api/speed-finish":
                sonuc = yonetici.hiz_yarisi_kaydet(
                    dogru=int(govde.get("dogru", 0)),
                    yanlis=int(govde.get("yanlis", 0)),
                    skor=int(govde.get("skor", 0)),
                    en_iyi_seri=int(govde.get("en_iyi_seri", 0)),
                )
                self._json_gonder(sonuc)
                return

            if yol == "/api/save-code":
                hedef_id = str(
                    govde.get("ders_id")
                    or govde.get("oyun_id")
                    or govde.get("bug_id")
                    or ""
                )
                kod = str(govde.get("kod", ""))
                if (
                    hedef_id in ders_haritasi
                    or hedef_id in oyun_haritasi
                    or hedef_id in bug_haritasi
                ):
                    yonetici.kod_taslagi_kaydet(hedef_id, kod)
                self._json_gonder({"kaydedildi": True})
                return

            if yol == "/api/apply-update":
                kaynak_url = govde.get("kaynak_url")
                sonuc = guncelleme_uygula(
                    aktif_data,
                    aktif_web,
                    kaynak_url=str(kaynak_url) if kaynak_url else None,
                )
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
