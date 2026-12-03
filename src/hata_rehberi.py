"""Python hata mesajlarini sade Turkce aciklama ve ipuclarina donusturur."""

from __future__ import annotations

import re
from typing import Any


HATA_SOZLUGU: dict[str, dict[str, str]] = {
    "SyntaxError": {
        "baslik": "Yazım Hatası (SyntaxError)",
        "aciklama": "Python yazdığın kodun yapısını anlayamadı. Genellikle eksik bir parantez, kapanmamış tırnak veya iki nokta (:) eksikliğinden olur.",
        "ipucu": "Parantezlerin (), tırnakların \"...\" ve if/for/def satırlarının sonundaki iki noktanın (:) tam olduğundan emin ol.",
    },
    "IndentationError": {
        "baslik": "Girinti Hatası (IndentationError)",
        "aciklama": "Python hangi kodun bir bloğa (if, for, while, def) ait olduğunu satır başındaki boşluklardan anlar.",
        "ipucu": "Blok içindeki satırları eşit miktarda (genellikle 4 boşluk / 1 Tab) içeriden başlat, gereksiz boşlukları temizle.",
    },
    "TabError": {
        "baslik": "Boşluk / Tab Karışıklığı (TabError)",
        "aciklama": "Aynı blok içinde hem Tab hem de boşluk karakteri karışık kullanılmış.",
        "ipucu": "Girinti için her satırda tutarlı olarak 4 boşluk kullan.",
    },
    "NameError": {
        "baslik": "Tanımsız İsim Hatası (NameError)",
        "aciklama": "Python kullandığın bir değişken veya fonksiyon adını tanıyamadı.",
        "ipucu": "İsmin doğru yazıldığından (büyük/küçük harf dahil) ve kullanmadan önce tanımlandığından emin ol. Metin yazmak istediysen tırnak içine al.",
    },
    "TypeError": {
        "baslik": "Veri Tipi Hatası (TypeError)",
        "aciklama": "Birbiriyle uyumlu olmayan veri tipleri arasında işlem yapılmaya çalışıldı (örneğin bir metin ile sayıyı + ile toplamak gibi).",
        "ipucu": "Değişken tiplerini kontrol et. Metin ile sayıyı birleştirirken f-string (f\"{ad} {sayi}\") veya str() kullanabilirsin.",
    },
    "ValueError": {
        "baslik": "Geçersiz Değer Hatası (ValueError)",
        "aciklama": "Fonksiyona doğru tipte ama geçersiz bir değer verildi (örneğin int(\"merhaba\") gibi).",
        "ipucu": "Dönüştürmeye çalıştığın değerin gerçekten beklenen biçimde olduğunu kontrol et.",
    },
    "ZeroDivisionError": {
        "baslik": "Sıfıra Bölme Hatası (ZeroDivisionError)",
        "aciklama": "Matematikte olduğu gibi Python'da da bir sayı 0'a bölünemez.",
        "ipucu": "Bölme işlemindeki bölen sayının 0 olmadığından emin ol.",
    },
    "IndexError": {
        "baslik": "Liste Sınırı Hatası (IndexError)",
        "aciklama": "Bir listede var olmayan bir sıra numarasına (indekse) erişmeye çalıştın.",
        "ipucu": "Unutma: Python'da liste sırası 0'dan başlar. 3 elemanlı bir listenin geçerli indeksleri 0, 1 ve 2'dir.",
    },
    "KeyError": {
        "baslik": "Eksik Anahtar Hatası (KeyError)",
        "aciklama": "Bir sözlükte (dict) bulunmayan bir anahtara erişmeye çalıştın.",
        "ipucu": "Anahtarın adını kontrol et veya güvenli erişim için .get() metodunu kullan.",
    },
    "AttributeError": {
        "baslik": "Özellik/Metot Hatası (AttributeError)",
        "aciklama": "Bu veri tipinin desteklemediği bir metot veya özellik çağrıldı.",
        "ipucu": "Metot adını doğru yazdığından ve doğru veri tipi (liste, metin, nesne vb.) üzerinde çağırdığından emin ol.",
    },
    "FileNotFoundError": {
        "baslik": "Dosya Bulunamadı Hatası (FileNotFoundError)",
        "aciklama": "Okumaya çalıştığın dosya henüz oluşturulmamış veya dosya adı yanlış yazılmış.",
        "ipucu": "Önce dosyayı 'w' moduyla oluşturduğundan ve dosya adını birebir doğru yazdığından emin ol.",
    },
    "PermissionError": {
        "baslik": "Dosya Erişim İzni Hatası (PermissionError)",
        "aciklama": "Pyss güvenlik sınırları dışındaki bir dosya yoluna erişmeye çalışıldı.",
        "ipucu": "Dosya işlemlerinde yalnızca 'notlar.txt' gibi sade dosya adları kullan.",
    },
    "ModuleNotFoundError": {
        "baslik": "Modül Bulunamadı Hatası (ModuleNotFoundError)",
        "aciklama": "import etmeye çalıştığın Python modülü bulunamadı.",
        "ipucu": "Modül adını doğru yazdığından emin ol (ör. import math, import random, import sqlite3).",
    },
    "EOFError": {
        "baslik": "Eksik Kullanıcı Girdisi (EOFError)",
        "aciklama": "Kodundaki input() komutu bir girdi bekledi ama yeterli satır verilmedi.",
        "ipucu": "Editörün altındaki '⌨️ Girdi (input)' kutusuna her input() için bir satır yaz veya çalıştırırken çıkan pencerede değer gir.",
    },
    "TimeoutError": {
        "baslik": "Zaman Aşımı (Sonsuz Döngü Olabilir)",
        "aciklama": "Kodun 3 saniyeden uzun sürdüğü için güvenlik amacıyla durduruldu.",
        "ipucu": "Özellikle while döngüsünde koşulun bir noktada False olmasını sağlayan bir sayaç/güncelleme eklediğinden emin ol.",
    },
    "SecurityError": {
        "baslik": "Kısıtlı İşlem",
        "aciklama": "Pyss öğrenme ortamı güvenliği için sistem dosyalarına veya ağa erişen bazı modül ve fonksiyonlar engellenmiştir.",
        "ipucu": "Temel Python komutlarını, math veya random gibi standart öğrenme modüllerini kullanabilirsin.",
    },
}


def hatayi_yorumla(hata_metni: str) -> dict[str, Any]:
    """Python stderr ciktisini analiz edip Turkce rehber sozlugu dondurur."""
    temiz = (hata_metni or "").strip()
    if not temiz:
        return {
            "tur": "BilinmeyenHata",
            "baslik": "Beklenmeyen Hata",
            "satir": None,
            "aciklama": "Kod çalışırken bir hata oluştu.",
            "ipucu": "Son yaptığın değişikliği kontrol edip tekrar dene.",
            "orijinal": "",
        }

    satir_no = _satir_numarasi_bul(temiz)
    hata_turu, detay = _hata_turu_ve_detay_bul(temiz)

    sablon = HATA_SOZLUGU.get(
        hata_turu,
        {
            "baslik": f"Python Hatası ({hata_turu})",
            "aciklama": "Kodun çalıştırılırken beklenmeyen bir durumla karşılaşıldı.",
            "ipucu": "Aşağıdaki teknik hata satırına bakarak ilgili satırı gözden geçir.",
        },
    )

    aciklama = sablon["aciklama"]
    ipucu = sablon["ipucu"]

    # Sik yapilan ozel hatalar icin daha hedefli Turkce aciklamalar
    if hata_turu == "NameError":
        eslesme = re.search(r"name '([^']+)' is not defined", detay)
        if eslesme:
            isim = eslesme.group(1)
            aciklama = f"'{isim}' adında bir değişken veya fonksiyon bulunamadı."
            if isim.lower() in {"pritn", "pirnt", "prnt", "printt", "prınt"}:
                ipucu = f"'{isim}' yerine doğru yazım olan print(...) kullanmalısın."
            elif isim.lower() in {"true", "false"}:
                ipucu = f"Python büyük/küçük harfe duyarlıdır. '{isim}' yerine '{isim.capitalize()}' yazmalısın."
            else:
                ipucu = (
                    f"'{isim}' bir değişkense önce değer atamalısın (ör: {isim} = ...). "
                    f"Eğer bunu bir yazı olarak yazdırmak istediysen tırnak içine al: \"{isim}\"."
                )
    elif hata_turu == "SyntaxError":
        if "expected ':'" in detay:
            aciklama = "Bu satırın sonunda iki nokta üst üste (:) eksik görünüyor."
            ipucu = "if, elif, else, for, while ve def satırlarının sonuna mutlaka ':' koy."
        elif "unterminated string literal" in detay or "EOL while scanning" in detay:
            aciklama = "Açtığın bir metin tırnağını kapatmayı unutmuşsun."
            ipucu = "Metnin başındaki tırnak işareti (\" veya ') ile sonundaki tırnak işaretinin eşleştiğini kontrol et."
        elif "was never closed" in detay:
            aciklama = "Açtığın bir parantezi kapatmayı unutmuşsun."
            ipucu = "Her '(' için karşılık gelen bir ')' olduğundan emin ol."
        elif "Missing parentheses in call to 'print'" in detay:
            aciklama = "Python 3'te print bir fonksiyondur ve parantez ile çağrılmalıdır."
            ipucu = "print(\"Merhaba\") şeklinde parantez kullan."
    elif hata_turu == "TypeError":
        if "can only concatenate str" in detay:
            aciklama = "Bir metin (str) ile bir sayıyı doğrudan '+' işaretiyle birleştiremezsin."
            ipucu = "Bunun yerine f-string (f\"{metin} {sayi}\") veya str(sayi) kullanabilirsin."
        elif "missing" in detay and "required positional argument" in detay:
            aciklama = "Fonksiyonu çağırırken eksik parametre (argüman) verdin."
            ipucu = "Fonksiyonun tanımında kaç parametre varsa çağırırken de o kadar değer göndermelisin."

    return {
        "tur": hata_turu,
        "baslik": sablon["baslik"],
        "satir": satir_no,
        "aciklama": aciklama,
        "ipucu": ipucu,
        "orijinal": temiz,
    }


def _satir_numarasi_bul(metin: str) -> int | None:
    eslesmeler = re.findall(r'File ".*?", line (\d+)', metin)
    if eslesmeler:
        try:
            return int(eslesmeler[-1])
        except ValueError:
            return None
    return None


def _hata_turu_ve_detay_bul(metin: str) -> tuple[str, str]:
    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    if not satirlar:
        return "BilinmeyenHata", ""

    son_satir = satirlar[-1]
    eslesme = re.match(r"^([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception)):?\s*(.*)$", son_satir)
    if eslesme:
        return eslesme.group(1), eslesme.group(2)

    return "RuntimeError", son_satir
