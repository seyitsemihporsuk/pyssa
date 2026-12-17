"""Pyss arka plan, hata rehberi, ilerleme, Boss oyunlari ve HTTP API testleri."""

from __future__ import annotations

import datetime
import json
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

SRC_DIZINI = Path(__file__).resolve().parent
PROJE_KOKU = SRC_DIZINI.parent
DATA_DIZINI = PROJE_KOKU / "data"

if str(SRC_DIZINI) not in sys.path:
    sys.path.insert(0, str(SRC_DIZINI))

from app import (  # noqa: E402
    buglari_yukle,
    dersleri_yukle,
    hizli_basvuru_yukle,
    oyunlari_yukle,
    sunucu_olustur,
)
import guncelleyici  # noqa: E402
from guncelleyici import guncelleme_kontrol_et, guncelleme_uygula  # noqa: E402
from hata_rehberi import hatayi_yorumla  # noqa: E402
from ilerleme import IlerlemeYoneticisi, yerel_tarihi_dogrula  # noqa: E402
from kod_calistirici import gorevi_kontrol_et, kodu_adim_adim_izle, kodu_calistir  # noqa: E402


class TestPyss(unittest.TestCase):
    """Pyss temel islevsellik, mufredat, Bug Avi ve Boss arenasi testleri."""

    def setUp(self) -> None:
        self.dersler = dersleri_yukle(DATA_DIZINI / "dersler.json")
        self.oyunlar = oyunlari_yukle(DATA_DIZINI / "oyunlar.json")
        self.buglar = buglari_yukle(DATA_DIZINI / "bug_avi.json")
        self.hizli_basvuru = hizli_basvuru_yukle(DATA_DIZINI / "hizli_basvuru.json")

    def test_tum_ders_ornek_cozumleri_gecer(self) -> None:
        self.assertEqual(len(self.dersler), 20)
        tum_soru_idleri = set()
        for ders in self.dersler:
            self.assertGreaterEqual(
                len(ders["anlatim"]),
                6,
                msg=f"{ders['id']} en az 6 detaylı anlatım bölümü içermeli.",
            )
            self.assertGreaterEqual(len(ders.get("kazanimlar", [])), 4)
            self.assertGreaterEqual(len(ders.get("sik_hatalar", [])), 3)
            self.assertTrue(ders.get("gercek_hayat", "").strip())
            self.assertEqual(
                len(ders["quiz"]),
                7,
                msg=f"{ders['id']} tam 7 quiz sorusu içermeli.",
            )
            for soru in ders["quiz"]:
                self.assertNotIn(soru["id"], tum_soru_idleri)
                tum_soru_idleri.add(soru["id"])
                self.assertEqual(len(soru["secenekler"]), 4)
                self.assertIn(soru["dogru_indeks"], {0, 1, 2, 3})
                self.assertTrue(soru["aciklama"].strip())

            sonuc = gorevi_kontrol_et(ders["gorev"]["ornek_cozum"], ders)
            self.assertTrue(
                sonuc["gecti"],
                msg=f"{ders['id']} örnek çözümü geçemedi: {sonuc}",
            )

    def test_tum_boss_oyun_cozumleri_gecer(self) -> None:
        self.assertEqual(len(self.oyunlar), 5)
        for oyun in self.oyunlar:
            sonuc = gorevi_kontrol_et(oyun["gorev"]["ornek_cozum"], oyun)
            self.assertTrue(
                sonuc["gecti"],
                msg=f"{oyun['id']} Boss örnek çözümü geçemedi: {sonuc}",
            )

    def test_bug_avi_ve_hizli_basvuru(self) -> None:
        self.assertEqual(len(self.buglar), 10)
        self.assertEqual(len(self.hizli_basvuru), 18)
        for bug in self.buglar:
            hatali = gorevi_kontrol_et(bug["gorev"]["baslangic_kodu"], bug)
            self.assertFalse(
                hatali["gecti"],
                msg=f"{bug['id']} hatalı kodu geçmemeliydi!",
            )
            duzgun = gorevi_kontrol_et(bug["gorev"]["ornek_cozum"], bug)
            self.assertTrue(
                duzgun["gecti"],
                msg=f"{bug['id']} örnek çözümü geçemedi: {duzgun}",
            )

    def test_input_komutu_calisir(self) -> None:
        kod = 'ad = input("Adın: ")\nyas = int(input("Yaşın: "))\nprint(f"Selam {ad}, {yas + 1}")'
        sonuc = kodu_calistir(kod, girdiler="Semih\n20")
        self.assertTrue(sonuc["basarili"], msg=str(sonuc))
        self.assertIn("Selam Semih, 21", sonuc["cikti"])

        # Girdi verilmezse EOFError + Turkce rehber donmeli
        eksik = kodu_calistir('ad = input("Adın: ")', girdiler="")
        self.assertFalse(eksik["basarili"])
        self.assertEqual(eksik["hata_rehberi"]["tur"], "EOFError")

    def test_ota_guncelleyici(self) -> None:
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

        with tempfile.TemporaryDirectory() as gecici:
            kok = Path(gecici)
            uzak_kok = kok / "uzak_repo"
            (uzak_kok / "data").mkdir(parents=True)
            (uzak_kok / "src" / "web").mkdir(parents=True)

            shutil.copy(DATA_DIZINI / "dersler.json", uzak_kok / "data" / "dersler.json")
            (uzak_kok / "src" / "web" / "index.html").write_text(
                "<html><body>Pyss v9.9.9 OTA</body></html>", encoding="utf-8"
            )
            (uzak_kok / "data" / "surum.json").write_text(
                json.dumps(
                    {
                        "uygulama": "Pyss",
                        "surum": "9.9.9",
                        "notlar": "OTA test güncellemesi",
                        "dosyalar": ["data/dersler.json", "src/web/index.html"],
                    }
                ),
                encoding="utf-8",
            )

            yerel_data = kok / "yerel_data"
            yerel_web = kok / "yerel_web"
            yerel_data.mkdir()
            yerel_web.mkdir()
            shutil.copy(DATA_DIZINI / "surum.json", yerel_data / "surum.json")
            (yerel_data / "ilerleme.json").write_text('{"xp": 999}', encoding="utf-8")

            class SessizHandler(SimpleHTTPRequestHandler):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, directory=str(uzak_kok), **kwargs)

                def log_message(self, format, *args):
                    return

            uzak_sunucu = ThreadingHTTPServer(("127.0.0.1", 0), SessizHandler)
            port = uzak_sunucu.server_address[1]
            t = threading.Thread(target=uzak_sunucu.serve_forever, daemon=True)
            t.start()

            try:
                taban = f"http://127.0.0.1:{port}"
                with mock.patch.object(guncelleyici, "VARSAYILAN_KAYNAK_URL", taban):
                    kontrol = guncelleme_kontrol_et(yerel_data)
                    self.assertTrue(kontrol["basarili"])
                    self.assertTrue(kontrol["guncelleme_var"])
                    self.assertEqual(kontrol["yeni_surum"], "9.9.9")

                    uygulama = guncelleme_uygula(yerel_data, yerel_web)
                    self.assertTrue(uygulama["basarili"])
                    self.assertEqual(uygulama["yeni_surum"], "9.9.9")
                    self.assertIn("Pyss v9.9.9 OTA", (yerel_web / "index.html").read_text(encoding="utf-8"))
                    # Kullanicinin ilerleme.json dosyasi kesinlikle korunmali
                    self.assertEqual(
                        json.loads((yerel_data / "ilerleme.json").read_text(encoding="utf-8"))["xp"],
                        999,
                    )
            finally:
                uzak_sunucu.shutdown()
                uzak_sunucu.server_close()
                t.join(timeout=2)

    def test_yanlis_cikti_kalir(self) -> None:
        ders1 = self.dersler[0]
        sonuc = gorevi_kontrol_et('print("Yanlış Yazı")', ders1)
        self.assertFalse(sonuc["gecti"])
        self.assertTrue(sonuc["basarili"])

    def test_turkce_hata_rehberi(self) -> None:
        calistirma = kodu_calistir('pritn("Merhaba")')
        self.assertFalse(calistirma["basarili"])
        rehber = calistirma["hata_rehberi"]
        self.assertIsNotNone(rehber)
        self.assertEqual(rehber["tur"], "NameError")
        self.assertIn("print", rehber["ipucu"])

        sozdizimi = kodu_calistir("if True\n    print(1)")
        self.assertFalse(sozdizimi["basarili"])
        self.assertEqual(sozdizimi["hata_rehberi"]["tur"], "SyntaxError")
        self.assertIn(":", sozdizimi["hata_rehberi"]["ipucu"])

        sifir_bolme = hatayi_yorumla("ZeroDivisionError: division by zero")
        self.assertEqual(sifir_bolme["tur"], "ZeroDivisionError")
        self.assertIn("0", sifir_bolme["aciklama"])

    def test_guvenlik_engeli(self) -> None:
        sonuc = kodu_calistir("import os\nprint(os.getcwd())")
        self.assertFalse(sonuc["basarili"])
        self.assertEqual(sonuc["hata_rehberi"]["tur"], "SecurityError")

        disari = kodu_calistir('open("../gizli.txt", "w")')
        self.assertFalse(disari["basarili"])
        self.assertEqual(disari["hata_rehberi"]["tur"], "PermissionError")

    def test_ilerleme_xp_kombo_ve_rozetler(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            yol = Path(gecici) / "ilerleme.json"
            yonetici = IlerlemeYoneticisi(
                yol,
                toplam_ders_sayisi=len(self.dersler),
                toplam_oyun_sayisi=len(self.oyunlar),
            )

            yonetici.hatali_deneme_kaydet("ders-1")
            sonuc1 = yonetici.gorev_tamamla("ders-1", 50, 'print("Merhaba Pyss")')
            self.assertEqual(sonuc1["kazanilan_xp"], 50)
            self.assertEqual(sonuc1["kombo_bonusu"], 0)
            yeni_idler = {r["id"] for r in sonuc1["yeni_rozetler"]}
            self.assertIn("ilk_adim", yeni_idler)
            self.assertIn("hata_avcisi", yeni_idler)

            # Ust uste ikinci dogru kombo bonusu (+10 XP) vermeli
            sonuc2 = yonetici.quiz_tamamla("ders-1", 35)
            self.assertEqual(sonuc2["kombo_bonusu"], 10)
            self.assertEqual(sonuc2["kazanilan_xp"], 45)

            # Ayni gorev tekrar yapilinca cift XP verilmemeli
            tekrar = yonetici.gorev_tamamla("ders-1", 50, 'print("Merhaba Pyss")')
            self.assertEqual(tekrar["kazanilan_xp"], 0)

            for ders in self.dersler:
                yonetici.gorev_tamamla(ders["id"], ders["gorev_xp"], ders["gorev"]["ornek_cozum"])
                yonetici.quiz_tamamla(ders["id"], ders["quiz_xp"])

            for oyun in self.oyunlar:
                yonetici.oyun_tamamla(oyun["id"], oyun["xp_odulu"], oyun["gorev"]["ornek_cozum"])

            hiz_sonuc = yonetici.hiz_yarisi_kaydet(dogru=6, yanlis=1, skor=680, en_iyi_seri=4)
            self.assertTrue(hiz_sonuc["yeni_rekor"])
            self.assertEqual(hiz_sonuc["kazanilan_xp"], 85)

            ozet = yonetici.ozet_olustur()
            for rozet_id in (
                "quiz_ustasi",
                "kod_kasifi",
                "oop_mimari",
                "veri_ustasi",
                "sozluk_ustasi",
                "boss_avcisi",
                "arena_sampiyonu",
                "hiz_sampiyonu",
                "pyss_mezunu",
            ):
                self.assertIn(rozet_id, ozet["rozetler"])
            self.assertEqual(len(ozet["tamamlanan_dersler"]), 20)
            self.assertEqual(len(ozet["tamamlanan_oyunlar"]), 5)

    def test_http_api_uctan_uca(self) -> None:
        with tempfile.TemporaryDirectory() as gecici:
            gecici_data = Path(gecici)
            shutil.copy(DATA_DIZINI / "dersler.json", gecici_data / "dersler.json")
            shutil.copy(DATA_DIZINI / "oyunlar.json", gecici_data / "oyunlar.json")
            shutil.copy(DATA_DIZINI / "bug_avi.json", gecici_data / "bug_avi.json")
            shutil.copy(
                DATA_DIZINI / "hizli_basvuru.json", gecici_data / "hizli_basvuru.json"
            )

            sunucu = sunucu_olustur(host="127.0.0.1", port=0, data_dizini=gecici_data)
            port = sunucu.server_address[1]
            thread = threading.Thread(target=sunucu.serve_forever, daemon=True)
            thread.start()

            try:
                base = f"http://127.0.0.1:{port}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

                # 1. Ana sayfa HTML ve PWA/syntax varliklari kontrolu
                with opener.open(f"{base}/") as resp:
                    html = resp.read().decode("utf-8")
                    self.assertEqual(resp.status, 200)
                    self.assertIn("Pyss", html)
                    self.assertIn("/manifest.json", html)
                    self.assertIn("/syntax.js", html)

                for pwa_yol in ("/manifest.json", "/sw.js", "/icon.svg", "/syntax.js"):
                    with opener.open(f"{base}{pwa_yol}") as resp:
                        self.assertEqual(resp.status, 200)
                        self.assertGreater(len(resp.read()), 20)

                # 1b. Cihaz bazli profil izolasyonu ve /api/sync kontrolu
                sync_istek = urllib.request.Request(
                    f"{base}/api/sync",
                    data=json.dumps(
                        {
                            "ilerleme": {
                                "xp": 240,
                                "tamamlanan_gorevler": ["ders-1"],
                                "tamamlanan_quizler": ["ders-1"],
                                "tamamlanan_dersler": ["ders-1"],
                            }
                        }
                    ).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "X-Pyss-Client": "telefon_test_1",
                    },
                    method="POST",
                )
                with opener.open(sync_istek) as resp:
                    sync_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(sync_yanit["ilerleme"]["xp"], 240)
                    self.assertIn("kod_kasifi", sync_yanit["ilerleme"]["rozetler"])

                # Baska cihaz sifirdan baslamali
                baska_cihaz = urllib.request.Request(
                    f"{base}/api/state",
                    headers={"X-Pyss-Client": "telefon_test_2"},
                )
                with opener.open(baska_cihaz) as resp:
                    diger_durum = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(diger_durum["ilerleme"]["xp"], 0)

                # 2. /api/state kontrolu
                with opener.open(f"{base}/api/state") as resp:
                    durum = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(durum["uygulama"], "Pyss")
                    self.assertEqual(len(durum["dersler"]), 20)
                    self.assertEqual(len(durum["oyunlar"]), 5)
                    self.assertNotIn("dogru_indeks", durum["dersler"][0]["quiz"][0])
                    self.assertNotIn("ornek_cozum", durum["oyunlar"][0]["gorev"])

                # 2b. /api/speed-questions, /api/speed-answer & /api/speed-finish kontrolu
                with opener.open(f"{base}/api/speed-questions") as resp:
                    hiz_veri = json.loads(resp.read().decode("utf-8"))
                    self.assertIn("oturum_id", hiz_veri)
                    self.assertGreaterEqual(len(hiz_veri["sorular"]), 20)
                    self.assertEqual(len(hiz_veri["sorular"][0]["secenekler"]), 4)
                    self.assertNotIn("dogru_indeks", hiz_veri["sorular"][0])

                soru_cevap_haritasi = {
                    s["id"]: s["dogru_indeks"]
                    for ders in self.dersler
                    for s in ders["quiz"]
                }
                for soru in hiz_veri["sorular"][:5]:
                    cevap_istek = urllib.request.Request(
                        f"{base}/api/speed-answer",
                        data=json.dumps(
                            {
                                "oturum_id": hiz_veri["oturum_id"],
                                "soru_id": soru["id"],
                                "secilen_indeks": soru_cevap_haritasi[soru["id"]],
                            }
                        ).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with opener.open(cevap_istek) as resp:
                        cevap_yanit = json.loads(resp.read().decode("utf-8"))
                        self.assertTrue(cevap_yanit["dogru_mu"])

                hiz_bitis = urllib.request.Request(
                    f"{base}/api/speed-finish",
                    data=json.dumps({"oturum_id": hiz_veri["oturum_id"]}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(hiz_bitis) as resp:
                    hiz_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(hiz_yanit["yeni_rekor"])
                    self.assertEqual(hiz_yanit["ilerleme"]["hiz_rekor_skor"], 700)
                    self.assertIn("hiz_sampiyonu", hiz_yanit["ilerleme"]["rozetler"])

                # 3. /api/check kontrolu
                istek = urllib.request.Request(
                    f"{base}/api/check",
                    data=json.dumps(
                        {"ders_id": "ders-1", "kod": 'print("Merhaba Pyss")'}
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(istek) as resp:
                    kontrol = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(kontrol["gecti"])
                    self.assertEqual(kontrol["kazanilan_xp"], 50)

                # 4. /api/quiz kontrolu (4/7 kalir, 7/7 gecer)
                ders1_quiz = self.dersler[0]["quiz"]
                dogru_cevaplar = {s["id"]: s["dogru_indeks"] for s in ders1_quiz}
                yetersiz_cevaplar = dict(dogru_cevaplar)
                for s in ders1_quiz[:3]:
                    yetersiz_cevaplar[s["id"]] = (s["dogru_indeks"] + 1) % 4
                kalma_istek = urllib.request.Request(
                    f"{base}/api/quiz",
                    data=json.dumps(
                        {"ders_id": "ders-1", "cevaplar": yetersiz_cevaplar}
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(kalma_istek) as resp:
                    kalma_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertFalse(kalma_yanit["gecti"])

                quiz_istek = urllib.request.Request(
                    f"{base}/api/quiz",
                    data=json.dumps(
                        {"ders_id": "ders-1", "cevaplar": dogru_cevaplar}
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(quiz_istek) as resp:
                    quiz_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(quiz_yanit["gecti"])
                    self.assertEqual(quiz_yanit["dogru_sayisi"], 7)

                # 5. /api/boss-check kontrolu (once kismi hasar, sonra zafer)
                kismi_boss = urllib.request.Request(
                    f"{base}/api/boss-check",
                    data=json.dumps(
                        {
                            "oyun_id": "boss-1",
                            "kod": 'def tahmin_kontrol(gizli, tahmin):\n    if tahmin == gizli:\n        return "Bildin!"\n    return "Yanlış"\nprint(tahmin_kontrol(42, 42))',
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(kismi_boss) as resp:
                    kismi_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertFalse(kismi_yanit["gecti"])
                    self.assertGreater(kismi_yanit["verilen_hasar"], 0)
                    self.assertGreater(kismi_yanit["kalan_hp"], 0)

                zafer_boss = urllib.request.Request(
                    f"{base}/api/boss-check",
                    data=json.dumps(
                        {
                            "oyun_id": "boss-1",
                            "kod": self.oyunlar[0]["gorev"]["ornek_cozum"],
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(zafer_boss) as resp:
                    zafer_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(zafer_yanit["gecti"])
                    self.assertEqual(zafer_yanit["kalan_hp"], 0)
                    self.assertEqual(zafer_yanit["kazanilan_xp"], 150)
                    self.assertIn("boss-1", zafer_yanit["ilerleme"]["tamamlanan_oyunlar"])

                # 6. /api/bug-check & /api/run (input() ile) kontrolu
                bug_istek = urllib.request.Request(
                    f"{base}/api/bug-check",
                    data=json.dumps(
                        {
                            "bug_id": "bug-1",
                            "kod": self.buglar[0]["gorev"]["ornek_cozum"],
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(bug_istek) as resp:
                    bug_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(bug_yanit["gecti"])
                    self.assertIn("bug-1", bug_yanit["ilerleme"]["tamamlanan_buglar"])
                    self.assertEqual(bug_yanit["ilerleme"]["gunluk_seri"], 1)
                    self.assertIn("gunluk_kahraman", bug_yanit["ilerleme"]["rozetler"])

                run_input_istek = urllib.request.Request(
                    f"{base}/api/run",
                    data=json.dumps(
                        {
                            "kod": 'ad = input("Ad: ")\nprint("Merhaba", ad)',
                            "girdiler": "Pyss",
                        }
                    ).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(run_input_istek) as resp:
                    run_yanit = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(run_yanit["basarili"])
                    self.assertIn("Merhaba Pyss", run_yanit["cikti"])
            finally:
                sunucu.shutdown()
                sunucu.server_close()
                thread.join(timeout=2)


    def test_p0_guvenlik_sertlestirme(self) -> None:
        # 1. kaynak_url parametresi kaldirilmis olmali
        with self.assertRaises(TypeError):
            guncelleme_uygula(DATA_DIZINI, DATA_DIZINI, kaynak_url="https://kotu.example")  # type: ignore[call-arg]

        with tempfile.TemporaryDirectory() as gecici:
            gecici_data = Path(gecici)
            for dosya in ("dersler.json", "oyunlar.json", "bug_avi.json", "hizli_basvuru.json", "surum.json"):
                shutil.copy(DATA_DIZINI / dosya, gecici_data / dosya)

            sunucu = sunucu_olustur(
                host="127.0.0.1",
                port=0,
                data_dizini=gecici_data,
                sunucu_modu=True,
            )
            port = sunucu.server_address[1]
            thread = threading.Thread(target=sunucu.serve_forever, daemon=True)
            thread.start()

            try:
                base = f"http://127.0.0.1:{port}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

                def post_durum(yol: str, govde: bytes) -> int:
                    req = urllib.request.Request(
                        f"{base}{yol}",
                        data=govde,
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    try:
                        with opener.open(req) as resp:
                            return resp.status
                    except urllib.error.HTTPError as exc:
                        return exc.code

                # 2. Sunucu modunda /api/apply-update ve /api/run 403 donmeli
                self.assertEqual(post_durum("/api/apply-update", b"{}"), 403)
                self.assertEqual(post_durum("/api/run", json.dumps({"kod": "print(1)"}).encode()), 403)
                self.assertEqual(
                    post_durum("/api/check", json.dumps({"ders_id": "ders-1", "kod": "print(1)"}).encode()),
                    403,
                )

                # 3. 64 KB uzeri istek 413 donmeli
                dev_govde = json.dumps({"kod": "a" * 70000}).encode("utf-8")
                self.assertEqual(post_durum("/api/save-code", dev_govde), 413)

                # 4. Tip dogrulama: bool/str/list hatalari 400 donmeli
                self.assertEqual(
                    post_durum("/api/speed-finish", json.dumps({"dogru": True, "skor": 100}).encode()),
                    400,
                )
                self.assertEqual(
                    post_durum("/api/speed-finish", json.dumps({"skor": "9999"}).encode()),
                    400,
                )
                self.assertEqual(
                    post_durum("/api/quiz", json.dumps({"ders_id": "ders-1", "cevaplar": [1, 2]}).encode()),
                    400,
                )
                self.assertEqual(
                    post_durum("/api/sync", json.dumps({"ilerleme": "gecersiz"}).encode()),
                    400,
                )
            finally:
                sunucu.shutdown()
                sunucu.server_close()
                thread.join(timeout=2)


    def test_p1_atomik_kayit_ve_yerel_tarih(self) -> None:
        # 1. Yerel tarih dogrulamasi: +-1 gun kabul, uzak tarih red
        bugun = datetime.date.today()
        dun = (bugun - datetime.timedelta(days=1)).isoformat()
        self.assertEqual(yerel_tarihi_dogrula(dun), dun)
        self.assertIsNone(yerel_tarihi_dogrula("2099-01-01"))

        # 2. Eszamanli yazimlarda JSON bozulmamali ve yerel seri artmali
        with tempfile.TemporaryDirectory() as gecici:
            yol = Path(gecici) / "ilerleme.json"
            yonetici_dun = IlerlemeYoneticisi(yol, toplam_ders_sayisi=20, yerel_tarih=dun)
            yonetici_dun.gorev_tamamla("ders-1", 50, 'print("Merhaba Pyss")')

            yonetici_bugun = IlerlemeYoneticisi(yol, toplam_ders_sayisi=20, yerel_tarih=bugun.isoformat())
            sonuc = yonetici_bugun.gorev_tamamla("ders-2", 50, 'print(2)')
            self.assertEqual(sonuc["ilerleme"]["gunluk_seri"], 2)

            hatalar: list[Exception] = []

            def yaz(indeks: int) -> None:
                try:
                    y = IlerlemeYoneticisi(yol, toplam_ders_sayisi=20)
                    y.kod_taslagi_kaydet(f"ders-{(indeks % 5) + 1}", f"print({indeks})")
                except Exception as exc:
                    hatalar.append(exc)

            is_parcaciklari = [threading.Thread(target=yaz, args=(i,)) for i in range(12)]
            for t in is_parcaciklari:
                t.start()
            for t in is_parcaciklari:
                t.join(timeout=5)
            self.assertEqual(hatalar, [])
            self.assertIsInstance(json.loads(yol.read_text(encoding="utf-8")), dict)


    def test_p2_ast_dogrulama_ve_quiz_dengesi(self) -> None:
        # 1. Yorum veya metin icinde anahtar kelime yazarak AST kontrolu asilamamali
        ders6 = next(d for d in self.dersler if d["id"] == "ders-6")
        sahte_dongu = '# for range\nprint("1\\n2\\n3\\n4\\n5")'
        sonuc6 = gorevi_kontrol_et(sahte_dongu, ders6)
        self.assertFalse(sonuc6["gecti"])

        ders8 = next(d for d in self.dersler if d["id"] == "ders-8")
        sahte_fonk = '# def topla return\nprint(15)'
        sonuc8 = gorevi_kontrol_et(sahte_fonk, ders8)
        self.assertFalse(sonuc8["gecti"])

        # 2. 140 quiz sorusunda A/B/C/D dogru sik dagilimi dengeli olmali
        sayac = {0: 0, 1: 0, 2: 0, 3: 0}
        for ders in self.dersler:
            for soru in ders["quiz"]:
                sayac[soru["dogru_indeks"]] += 1
        for indeks, adet in sayac.items():
            self.assertGreaterEqual(adet, 30, msg=f"Şık {indeks} çok az ({adet})")
            self.assertLessEqual(adet, 40, msg=f"Şık {indeks} çok fazla ({adet})")


    def test_p3_yeni_ozellikler(self) -> None:
        # 1. Adim adim kod izleyici (sys.settrace)
        iz = kodu_adim_adim_izle("toplam = 0\nfor i in range(1, 4):\n    toplam += i\nprint(toplam)\n")
        self.assertTrue(iz["basarili"], msg=str(iz))
        self.assertGreaterEqual(len(iz["adimlar"]), 4)
        self.assertEqual(iz["cikti"].strip(), "6")
        self.assertEqual(iz["adimlar"][-1]["degiskenler"].get("toplam"), "6")

        # 2. Aralikli tekrar (Spaced Repetition)
        with tempfile.TemporaryDirectory() as gecici:
            yol = Path(gecici) / "ilerleme.json"
            y = IlerlemeYoneticisi(yol, toplam_ders_sayisi=20)
            ozet1 = y.tekrar_kaydet("ders-3", basarili_mi=False)
            self.assertTrue(any(o["ders_id"] == "ders-3" for o in ozet1["tekrar_onerileri"]))

            ozet2 = y.tekrar_kaydet("ders-3", basarili_mi=True)
            self.assertFalse(any(o["ders_id"] == "ders-3" for o in ozet2["tekrar_onerileri"]))
            self.assertEqual(ozet2["tekrar_kuyrugu"]["ders-3"]["aralik_gun"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
