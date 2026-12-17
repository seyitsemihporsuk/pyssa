"""Pyss ilerleme, XP, seviye, kombo, gunluk seri ve rozet verilerini yonetir."""

from __future__ import annotations

import datetime
import json
import os
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

_KILIT_YARATMA_KILIDI = threading.Lock()
_DOSYA_KILITLERI: dict[Path, threading.RLock] = {}


def _dosya_kilidi_al(dosya_yolu: Path) -> threading.RLock:
    """Her ilerleme dosyasi icin tekil yeniden girilebilir kilit dondurur."""
    anahtar = dosya_yolu.resolve()
    with _KILIT_YARATMA_KILIDI:
        kilit = _DOSYA_KILITLERI.get(anahtar)
        if kilit is None:
            kilit = threading.RLock()
            _DOSYA_KILITLERI[anahtar] = kilit
        return kilit


def yerel_tarihi_dogrula(tarih_metni: str | None) -> str | None:
    """Istemciden gelen YYYY-MM-DD tarihini (+-1 gun saat dilimi toleransiyla) dogrular."""
    if not tarih_metni or not isinstance(tarih_metni, str):
        return None
    try:
        hedef = datetime.date.fromisoformat(tarih_metni.strip())
    except ValueError:
        return None
    sunucu_bugun = datetime.date.today()
    if abs((hedef - sunucu_bugun).days) > 1:
        return None
    return hedef.isoformat()

SEVIYE_ADIMI_XP = 100
KOMBO_BONUS_XP = 10

UNVANLAR = [
    (1, "Python Çırağı"),
    (2, "Kod Kaşifi"),
    (3, "Mantık Ustası"),
    (4, "Python Yolcusu"),
    (5, "Modül Bilgini"),
    (7, "OOP Mimarı"),
    (10, "Zindan Savaşçısı"),
    (15, "Pyss Efsanesi"),
]

ROZET_KATALOGU: list[dict[str, str]] = [
    {
        "id": "ilk_adim",
        "ad": "İlk Adım",
        "ikon": "🚀",
        "aciklama": "İlk kod görevini başarıyla tamamladın.",
    },
    {
        "id": "hata_avcisi",
        "ad": "Hata Avcısı",
        "ikon": "🛠️",
        "aciklama": "Bir hatayı Türkçe hata rehberiyle düzeltip görevi geçtin.",
    },
    {
        "id": "quiz_ustasi",
        "ad": "Quiz Ustası",
        "ikon": "🧠",
        "aciklama": "En az 3 dersin mini quizini başarıyla geçtin.",
    },
    {
        "id": "kod_kasifi",
        "ad": "Kod Kaşifi",
        "ikon": "⭐",
        "aciklama": "200 XP sınırını aştın.",
    },
    {
        "id": "oop_mimari",
        "ad": "OOP Mimarı",
        "ikon": "🏗️",
        "aciklama": "Python'da OOP dersinin kod görevini tamamladın.",
    },
    {
        "id": "veri_ustasi",
        "ad": "Veri Tabanı Ustası",
        "ikon": "🗄️",
        "aciklama": "SQLite Veri Tabanı dersinin kod görevini tamamladın.",
    },
    {
        "id": "sozluk_ustasi",
        "ad": "Sözlük Ustası",
        "ikon": "📚",
        "aciklama": "Sözlükler, Demetler ve Kümeler dersini tamamladın.",
    },
    {
        "id": "boss_avcisi",
        "ad": "İlk Boss Avcısı",
        "ikon": "⚔️",
        "aciklama": "Oyun Arenası'nda ilk Boss projesini yendin!",
    },
    {
        "id": "arena_sampiyonu",
        "ad": "Arena Şampiyonu",
        "ikon": "👑",
        "aciklama": "Oyun Arenası'ndaki tüm 5 Boss projesini fethettin!",
    },
    {
        "id": "hiz_sampiyonu",
        "ad": "Hız Şampiyonu",
        "ikon": "⚡",
        "aciklama": "Hız Yarışı'nda 500+ puan toplayarak hızını kanıtladın!",
    },
    {
        "id": "pyss_mezunu",
        "ad": "Pyss Mezunu",
        "ikon": "🏆",
        "aciklama": "Tüm derslerin hem kod görevini hem quizini tamamladın!",
    },
    {
        "id": "bug_avcisi",
        "ad": "Bug Avcısı",
        "ikon": "🐛",
        "aciklama": "En az 3 Bug Avı hatasını başarıyla düzelttin!",
    },
    {
        "id": "bug_efsanesi",
        "ad": "Hata İmparatoru",
        "ikon": "🛡️",
        "aciklama": "Tüm 10 Bug Avı görevini hatasız temizledin!",
    },
    {
        "id": "gunluk_kahraman",
        "ad": "Günlük Kahraman",
        "ikon": "🔥",
        "aciklama": "Bir günde Günün 3 Görevinin tamamını bitirdin!",
    },
]


def varsayilan_ilerleme() -> dict[str, Any]:
    """Yeni baslayan bir kullanici icin bos ilerleme yapisini dondurur."""
    return {
        "xp": 0,
        "kombo": 0,
        "en_yuksek_kombo": 0,
        "hiz_rekor_skor": 0,
        "hiz_en_iyi_seri": 0,
        "hiz_oyun_sayisi": 0,
        "tamamlanan_gorevler": [],
        "tamamlanan_quizler": [],
        "tamamlanan_dersler": [],
        "tamamlanan_oyunlar": [],
        "tamamlanan_buglar": [],
        "hatali_deneme_dersleri": [],
        "cozulen_hata_sayisi": 0,
        "rozetler": [],
        "kayitli_kodlar": {},
        "gunluk_seri": 0,
        "en_uzun_seri": 0,
        "son_aktif_gun": "",
        "gunluk_tarih": "",
        "gunluk_kod_sayisi": 0,
        "gunluk_bug_sayisi": 0,
        "gunluk_hiz_en_iyi": 0,
        "tamamlanan_gunluk_gorevler": [],
        "tekrar_kuyrugu": {},
    }


def _gunluk_durumu_guncelle(
    veri: dict[str, Any],
    bugun_str: str | None = None,
) -> None:
    """Tarih degistiyse gunluk gorev sayaclarini bugune gore sifirlar."""
    bugun = bugun_str or datetime.date.today().isoformat()
    if veri.get("gunluk_tarih") != bugun:
        veri["gunluk_tarih"] = bugun
        veri["gunluk_kod_sayisi"] = 0
        veri["gunluk_bug_sayisi"] = 0
        veri["gunluk_hiz_en_iyi"] = 0
        veri["tamamlanan_gunluk_gorevler"] = []


def _seri_guncelle(
    veri: dict[str, Any],
    bugun_str: str | None = None,
) -> None:
    """Kullanici bugun bir gorev tamamladiginda gunluk aktiflik serisini gunceller."""
    bugun_tarih = (
        datetime.date.fromisoformat(bugun_str)
        if bugun_str
        else datetime.date.today()
    )
    bugun = bugun_tarih.isoformat()
    dun = (bugun_tarih - datetime.timedelta(days=1)).isoformat()
    son_aktif = veri.get("son_aktif_gun", "")

    if son_aktif == bugun:
        veri["gunluk_seri"] = max(1, int(veri.get("gunluk_seri", 0)))
    elif son_aktif == dun:
        veri["gunluk_seri"] = int(veri.get("gunluk_seri", 0)) + 1
    else:
        veri["gunluk_seri"] = 1

    veri["son_aktif_gun"] = bugun
    veri["en_uzun_seri"] = max(int(veri.get("en_uzun_seri", 0)), veri["gunluk_seri"])


def _gunluk_gorev_listesi(veri: dict[str, Any]) -> list[dict[str, Any]]:
    """Gunun 3 gorevini ve mevcut ilerleme durumunu hesaplar."""
    kod_sayisi = int(veri.get("gunluk_kod_sayisi", 0))
    bug_sayisi = int(veri.get("gunluk_bug_sayisi", 0))
    hiz_en_iyi = int(veri.get("gunluk_hiz_en_iyi", 0))
    return [
        {
            "id": "dq_kod",
            "baslik": "1 Ders veya Boss Görevi Çöz",
            "hedef": 1,
            "mevcut": min(1, kod_sayisi),
            "xp": 30,
            "tamamlandi": kod_sayisi >= 1,
        },
        {
            "id": "dq_bug",
            "baslik": "1 Bug Avı Hatasını Düzelt",
            "hedef": 1,
            "mevcut": min(1, bug_sayisi),
            "xp": 30,
            "tamamlandi": bug_sayisi >= 1,
        },
        {
            "id": "dq_hiz",
            "baslik": "Hız Yarışı'nda 300+ Puan Yap",
            "hedef": 300,
            "mevcut": min(300, hiz_en_iyi),
            "xp": 40,
            "tamamlandi": hiz_en_iyi >= 300,
        },
    ]


def _gunluk_odulleri_kontrol_et(veri: dict[str, Any]) -> list[dict[str, Any]]:
    """Yeni tamamlanan gunluk gorevlerin XP odullerini verir ve listesini dondurur."""
    yeni_oduller: list[dict[str, Any]] = []
    tamamlanan = veri.setdefault("tamamlanan_gunluk_gorevler", [])
    for gorev in _gunluk_gorev_listesi(veri):
        if gorev["tamamlandi"] and gorev["id"] not in tamamlanan:
            tamamlanan.append(gorev["id"])
            veri["xp"] = int(veri.get("xp", 0)) + int(gorev["xp"])
            yeni_oduller.append(gorev)
    return yeni_oduller


class IlerlemeYoneticisi:
    """data/ilerleme.json dosyasini okur, gunceller ve rozetleri hesaplar."""

    def __init__(
        self,
        dosya_yolu: Path,
        toplam_ders_sayisi: int,
        toplam_oyun_sayisi: int = 0,
        toplam_bug_sayisi: int = 0,
        yerel_tarih: str | None = None,
    ) -> None:
        self.dosya_yolu = dosya_yolu
        self.toplam_ders_sayisi = toplam_ders_sayisi
        self.toplam_oyun_sayisi = toplam_oyun_sayisi
        self.toplam_bug_sayisi = toplam_bug_sayisi
        self.yerel_tarih = yerel_tarihi_dogrula(yerel_tarih)
        self._kilit = _dosya_kilidi_al(dosya_yolu)
        self.dosya_yolu.parent.mkdir(parents=True, exist_ok=True)
        with self._kilit:
            if not self.dosya_yolu.exists():
                self._kaydet(varsayilan_ilerleme())

    def yukle(self) -> dict[str, Any]:
        """Kayitli ilerleme verisini okur; bozuksa varsayilana doner."""
        with self._kilit:
            if not self.dosya_yolu.exists():
                veri = varsayilan_ilerleme()
                self._kaydet(veri)
                return veri

            try:
                with open(self.dosya_yolu, "r", encoding="utf-8") as dosya:
                    ham = json.load(dosya)
                if not isinstance(ham, dict):
                    ham = varsayilan_ilerleme()
            except (OSError, json.JSONDecodeError):
                ham = varsayilan_ilerleme()

            veri = varsayilan_ilerleme()
            veri.update(ham)
            return veri

    _gunluk_durumu_guncelle = staticmethod(_gunluk_durumu_guncelle)
    _seri_guncelle = staticmethod(_seri_guncelle)
    _gunluk_gorev_listesi = staticmethod(_gunluk_gorev_listesi)
    _gunluk_odulleri_kontrol_et = staticmethod(_gunluk_odulleri_kontrol_et)

    def ozet_olustur(self, veri: dict[str, Any] | None = None) -> dict[str, Any]:
        """Arayuzun ihtiyac duydugu seviye, XP, kombo ve gunluk gorev bilgilerini hesaplar."""
        if veri is None:
            veri = self.yukle()

        gorunum = dict(veri)
        gorunum["tamamlanan_gunluk_gorevler"] = list(
            gorunum.get("tamamlanan_gunluk_gorevler", [])
        )
        _gunluk_durumu_guncelle(gorunum, self.yerel_tarih)

        xp = int(gorunum.get("xp", 0))
        seviye = (xp // SEVIYE_ADIMI_XP) + 1
        mevcut_seviye_xp = xp % SEVIYE_ADIMI_XP
        sonraki_seviye_xp = SEVIYE_ADIMI_XP

        unvan = UNVANLAR[0][1]
        for sinir, ad in UNVANLAR:
            if seviye >= sinir:
                unvan = ad

        bugun_str = self.yerel_tarih or datetime.date.today().isoformat()
        tekrar_kuyrugu = gorunum.get("tekrar_kuyrugu")
        if not isinstance(tekrar_kuyrugu, dict):
            tekrar_kuyrugu = {}
        tekrar_onerileri = []
        for ders_id, kayit in tekrar_kuyrugu.items():
            if not isinstance(kayit, dict):
                continue
            sonraki = str(kayit.get("sonraki_tarih", ""))
            if sonraki and sonraki <= bugun_str:
                tekrar_onerileri.append(
                    {
                        "ders_id": ders_id,
                        "sonraki_tarih": sonraki,
                        "aralik_gun": int(kayit.get("aralik_gun", 1)),
                        "hata_sayisi": int(kayit.get("hata_sayisi", 0)),
                    }
                )

        return {
            **gorunum,
            "seviye": seviye,
            "unvan": unvan,
            "mevcut_seviye_xp": mevcut_seviye_xp,
            "sonraki_seviye_xp": sonraki_seviye_xp,
            "toplam_ders_sayisi": self.toplam_ders_sayisi,
            "toplam_oyun_sayisi": self.toplam_oyun_sayisi,
            "toplam_bug_sayisi": self.toplam_bug_sayisi,
            "gunluk_gorevler": _gunluk_gorev_listesi(gorunum),
            "tekrar_onerileri": tekrar_onerileri,
            "rozet_katalogu": ROZET_KATALOGU,
        }

    def tekrar_kaydet(self, ders_id: str, basarili_mi: bool) -> dict[str, Any]:
        """Aralikli tekrar (spaced repetition) kuyrugunu gunceller (1 -> 3 -> 7 -> 14 gun)."""
        with self._kilit:
            veri = self.yukle()
            kuyruk = veri.setdefault("tekrar_kuyrugu", {})
            if not isinstance(kuyruk, dict):
                kuyruk = {}
                veri["tekrar_kuyrugu"] = kuyruk
            bugun = (
                datetime.date.fromisoformat(self.yerel_tarih)
                if self.yerel_tarih
                else datetime.date.today()
            )
            mevcut = kuyruk.get(ders_id) if isinstance(kuyruk.get(ders_id), dict) else {}
            if basarili_mi:
                eski_aralik = int(mevcut.get("aralik_gun", 1))
                adimlar = {1: 3, 3: 7, 7: 14, 14: 30}
                yeni_aralik = adimlar.get(eski_aralik, 14)
                kuyruk[ders_id] = {
                    "aralik_gun": yeni_aralik,
                    "sonraki_tarih": (bugun + datetime.timedelta(days=yeni_aralik)).isoformat(),
                    "hata_sayisi": int(mevcut.get("hata_sayisi", 0)),
                }
            else:
                # Basarisiz denemede hemen bugun tekrar listesine dusur
                kuyruk[ders_id] = {
                    "aralik_gun": 1,
                    "sonraki_tarih": bugun.isoformat(),
                    "hata_sayisi": int(mevcut.get("hata_sayisi", 0)) + 1,
                }
            self._kaydet(veri)
            return self.ozet_olustur(veri)

    def hatali_deneme_kaydet(self, hedef_id: str) -> None:
        """Kullanicinin hata ile karsilastigini isaretler ve komboyu sifirlar."""
        with self._kilit:
            veri = self.yukle()
            if hedef_id not in veri["hatali_deneme_dersleri"]:
                veri["hatali_deneme_dersleri"].append(hedef_id)
            veri["kombo"] = 0
            self._kaydet(veri)

    def kombo_sifirla(self) -> None:
        """Basarisiz denemede kombo serisini sifirlar."""
        with self._kilit:
            veri = self.yukle()
            if veri["kombo"] != 0:
                veri["kombo"] = 0
                self._kaydet(veri)

    def kod_taslagi_kaydet(self, hedef_id: str, kod: str) -> None:
        """Kullanicinin ilgili ders, oyun veya bug gorevinde yazdigi son kodu saklar."""
        with self._kilit:
            veri = self.yukle()
            veri["kayitli_kodlar"][hedef_id] = kod
            self._kaydet(veri)

    def gorev_tamamla(self, ders_id: str, xp_odulu: int, kod: str) -> dict[str, Any]:
        """Kod gorevi gecildiginde XP, kombo, gunluk gorev ve rozetleri gunceller."""
        with self._kilit:
            veri = self.yukle()
            _gunluk_durumu_guncelle(veri, self.yerel_tarih)
            veri["kayitli_kodlar"][ders_id] = kod

            kazanilan_xp = 0
            kombo_bonusu = 0
            if ders_id not in veri["tamamlanan_gorevler"]:
                veri["tamamlanan_gorevler"].append(ders_id)
                veri["kombo"] += 1
                veri["en_yuksek_kombo"] = max(veri["en_yuksek_kombo"], veri["kombo"])
                if veri["kombo"] >= 2:
                    kombo_bonusu = KOMBO_BONUS_XP
                kazanilan_xp = xp_odulu + kombo_bonusu
                veri["xp"] += kazanilan_xp

            if ders_id in veri["hatali_deneme_dersleri"]:
                veri["cozulen_hata_sayisi"] += 1
                veri["hatali_deneme_dersleri"].remove(ders_id)

            if (
                ders_id in veri["tamamlanan_quizler"]
                and ders_id not in veri["tamamlanan_dersler"]
            ):
                veri["tamamlanan_dersler"].append(ders_id)

            veri["gunluk_kod_sayisi"] += 1
            _seri_guncelle(veri, self.yerel_tarih)
            yeni_gunluk_oduller = _gunluk_odulleri_kontrol_et(veri)
            yeni_rozetler = self._rozetleri_guncelle(veri)
            self._kaydet(veri)

            return {
                "kazanilan_xp": kazanilan_xp,
                "kombo_bonusu": kombo_bonusu,
                "yeni_rozetler": yeni_rozetler,
                "yeni_gunluk_oduller": yeni_gunluk_oduller,
                "ilerleme": self.ozet_olustur(veri),
            }

    def quiz_tamamla(self, ders_id: str, xp_odulu: int) -> dict[str, Any]:
        """Ders quizi gecildiginde XP, kombo, gunluk seri ve rozetleri gunceller."""
        with self._kilit:
            veri = self.yukle()
            _gunluk_durumu_guncelle(veri, self.yerel_tarih)

            kazanilan_xp = 0
            kombo_bonusu = 0
            if ders_id not in veri["tamamlanan_quizler"]:
                veri["tamamlanan_quizler"].append(ders_id)
                veri["kombo"] += 1
                veri["en_yuksek_kombo"] = max(veri["en_yuksek_kombo"], veri["kombo"])
                if veri["kombo"] >= 2:
                    kombo_bonusu = KOMBO_BONUS_XP
                kazanilan_xp = xp_odulu + kombo_bonusu
                veri["xp"] += kazanilan_xp

            if (
                ders_id in veri["tamamlanan_gorevler"]
                and ders_id not in veri["tamamlanan_dersler"]
            ):
                veri["tamamlanan_dersler"].append(ders_id)

            _seri_guncelle(veri, self.yerel_tarih)
            yeni_gunluk_oduller = _gunluk_odulleri_kontrol_et(veri)
            yeni_rozetler = self._rozetleri_guncelle(veri)
            self._kaydet(veri)

            return {
                "kazanilan_xp": kazanilan_xp,
                "kombo_bonusu": kombo_bonusu,
                "yeni_rozetler": yeni_rozetler,
                "yeni_gunluk_oduller": yeni_gunluk_oduller,
                "ilerleme": self.ozet_olustur(veri),
            }

    def oyun_tamamla(self, oyun_id: str, xp_odulu: int, kod: str) -> dict[str, Any]:
        """Boss oyun projesi gecildiginde XP, kombo, gunluk gorev ve Boss rozetlerini gunceller."""
        with self._kilit:
            veri = self.yukle()
            _gunluk_durumu_guncelle(veri, self.yerel_tarih)
            veri["kayitli_kodlar"][oyun_id] = kod

            kazanilan_xp = 0
            kombo_bonusu = 0
            if oyun_id not in veri["tamamlanan_oyunlar"]:
                veri["tamamlanan_oyunlar"].append(oyun_id)
                veri["kombo"] += 1
                veri["en_yuksek_kombo"] = max(veri["en_yuksek_kombo"], veri["kombo"])
                if veri["kombo"] >= 2:
                    kombo_bonusu = KOMBO_BONUS_XP
                kazanilan_xp = xp_odulu + kombo_bonusu
                veri["xp"] += kazanilan_xp

            if oyun_id in veri["hatali_deneme_dersleri"]:
                veri["cozulen_hata_sayisi"] += 1
                veri["hatali_deneme_dersleri"].remove(oyun_id)

            veri["gunluk_kod_sayisi"] += 1
            _seri_guncelle(veri, self.yerel_tarih)
            yeni_gunluk_oduller = _gunluk_odulleri_kontrol_et(veri)
            yeni_rozetler = self._rozetleri_guncelle(veri)
            self._kaydet(veri)

            return {
                "kazanilan_xp": kazanilan_xp,
                "kombo_bonusu": kombo_bonusu,
                "yeni_rozetler": yeni_rozetler,
                "yeni_gunluk_oduller": yeni_gunluk_oduller,
                "ilerleme": self.ozet_olustur(veri),
            }

    def bug_tamamla(self, bug_id: str, xp_odulu: int, kod: str) -> dict[str, Any]:
        """Bug Avi gorevi gecildiginde XP, kombo, gunluk gorev ve rozetleri gunceller."""
        with self._kilit:
            veri = self.yukle()
            _gunluk_durumu_guncelle(veri, self.yerel_tarih)
            veri["kayitli_kodlar"][bug_id] = kod

            kazanilan_xp = 0
            kombo_bonusu = 0
            if bug_id not in veri["tamamlanan_buglar"]:
                veri["tamamlanan_buglar"].append(bug_id)
                veri["kombo"] += 1
                veri["en_yuksek_kombo"] = max(veri["en_yuksek_kombo"], veri["kombo"])
                if veri["kombo"] >= 2:
                    kombo_bonusu = KOMBO_BONUS_XP
                kazanilan_xp = xp_odulu + kombo_bonusu
                veri["xp"] += kazanilan_xp

            if bug_id in veri["hatali_deneme_dersleri"]:
                veri["cozulen_hata_sayisi"] += 1
                veri["hatali_deneme_dersleri"].remove(bug_id)

            veri["gunluk_bug_sayisi"] += 1
            _seri_guncelle(veri, self.yerel_tarih)
            yeni_gunluk_oduller = _gunluk_odulleri_kontrol_et(veri)
            yeni_rozetler = self._rozetleri_guncelle(veri)
            self._kaydet(veri)

            return {
                "kazanilan_xp": kazanilan_xp,
                "kombo_bonusu": kombo_bonusu,
                "yeni_rozetler": yeni_rozetler,
                "yeni_gunluk_oduller": yeni_gunluk_oduller,
                "ilerleme": self.ozet_olustur(veri),
            }

    def hiz_yarisi_kaydet(
        self,
        dogru: int,
        yanlis: int,
        skor: int,
        en_iyi_seri: int,
    ) -> dict[str, Any]:
        """Hiz Yarisi sonucunu, rekoru, XP'yi, gunluk gorevleri ve rozetleri gunceller."""
        with self._kilit:
            veri = self.yukle()
            _gunluk_durumu_guncelle(veri, self.yerel_tarih)
            dogru = max(0, int(dogru))
            skor = max(0, int(skor))
            en_iyi_seri = max(0, int(en_iyi_seri))

            veri["hiz_oyun_sayisi"] += 1
            yeni_rekor = skor > veri["hiz_rekor_skor"] and skor > 0
            if yeni_rekor:
                veri["hiz_rekor_skor"] = skor
            if en_iyi_seri > veri["hiz_en_iyi_seri"]:
                veri["hiz_en_iyi_seri"] = en_iyi_seri

            kazanilan_xp = min(120, dogru * 10)
            if yeni_rekor:
                kazanilan_xp += 25
            veri["xp"] += kazanilan_xp

            veri["gunluk_hiz_en_iyi"] = max(int(veri.get("gunluk_hiz_en_iyi", 0)), skor)
            _seri_guncelle(veri, self.yerel_tarih)
            yeni_gunluk_oduller = _gunluk_odulleri_kontrol_et(veri)
            yeni_rozetler = self._rozetleri_guncelle(veri)
            self._kaydet(veri)

            return {
                "yeni_rekor": yeni_rekor,
                "kazanilan_xp": kazanilan_xp,
                "yeni_rozetler": yeni_rozetler,
                "yeni_gunluk_oduller": yeni_gunluk_oduller,
                "ilerleme": self.ozet_olustur(veri),
            }

    def geri_yukle(self, veri: dict[str, Any]) -> dict[str, Any]:
        """Tarayici yedeginden gelen ilerlemeyi dogrulayip kaydeder."""
        with self._kilit:
            temiz = varsayilan_ilerleme()
            temiz.update(veri)
            self._rozetleri_guncelle(temiz)
            self._kaydet(temiz)
            return self.ozet_olustur(temiz)

    def sifirla(self) -> dict[str, Any]:
        """Tum ilerlemeyi sifirlar."""
        with self._kilit:
            veri = varsayilan_ilerleme()
            self._kaydet(veri)
            return self.ozet_olustur(veri)

    def _rozetleri_guncelle(self, veri: dict[str, Any]) -> list[dict[str, str]]:
        mevcut = set(veri["rozetler"])
        yeni_idler: list[str] = []

        kosullar = {
            "ilk_adim": len(veri["tamamlanan_gorevler"]) >= 1,
            "hata_avcisi": veri["cozulen_hata_sayisi"] >= 1,
            "quiz_ustasi": len(veri["tamamlanan_quizler"]) >= 3,
            "kod_kasifi": veri["xp"] >= 200,
            "oop_mimari": "ders-12" in veri["tamamlanan_gorevler"],
            "veri_ustasi": "ders-13" in veri["tamamlanan_gorevler"],
            "sozluk_ustasi": "ders-14" in veri["tamamlanan_gorevler"],
            "boss_avcisi": len(veri["tamamlanan_oyunlar"]) >= 1,
            "arena_sampiyonu": (
                self.toplam_oyun_sayisi > 0
                and len(veri["tamamlanan_oyunlar"]) >= self.toplam_oyun_sayisi
            ),
            "hiz_sampiyonu": veri["hiz_rekor_skor"] >= 500,
            "pyss_mezunu": len(veri["tamamlanan_dersler"]) >= self.toplam_ders_sayisi,
            "bug_avcisi": len(veri["tamamlanan_buglar"]) >= 3,
            "bug_efsanesi": (
                self.toplam_bug_sayisi > 0
                and len(veri["tamamlanan_buglar"]) >= self.toplam_bug_sayisi
            ),
            "gunluk_kahraman": len(set(veri["tamamlanan_gunluk_gorevler"])) >= 3,
        }

        for rozet_id, saglandi in kosullar.items():
            if saglandi and rozet_id not in mevcut:
                veri["rozetler"].append(rozet_id)
                yeni_idler.append(rozet_id)

        return [r for r in ROZET_KATALOGU if r["id"] in yeni_idler]

    def _kaydet(self, veri: dict[str, Any]) -> None:
        self.dosya_yolu.parent.mkdir(parents=True, exist_ok=True)
        gecici_yol: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(self.dosya_yolu.parent),
                prefix=f".{self.dosya_yolu.name}.",
                suffix=".tmp",
                delete=False,
            ) as gecici:
                gecici_yol = Path(gecici.name)
                json.dump(veri, gecici, ensure_ascii=False, indent=2)
                gecici.flush()
                os.fsync(gecici.fileno())
            for deneme in range(5):
                try:
                    os.replace(gecici_yol, self.dosya_yolu)
                    break
                except PermissionError:
                    if deneme == 4:
                        raise
                    time.sleep(0.015)
        except Exception:
            if gecici_yol and gecici_yol.exists():
                try:
                    gecici_yol.unlink()
                except OSError:
                    pass
            raise
