# 🐍 Pyss — Sıfırdan Python Öğrenme Uygulaması

**Pyss**, sıfırdan Python öğrenmek isteyenler için geliştirilmiş, kurulum gerektirmeyen etkileşimli bir Türkçe web uygulamasıdır.

## Özellikler
- **20 Kapsamlı & Derin Türkçe Ders (Başlangıçtan Orta-İleri Seviyeye):** Her derste *"Neler Öğreneceksin?"* özeti, 6 maddeli derin konu anlatımı, **120 tek tıkla denenebilir kod örneği + beklenen çıktı**, **60 Yanlış/Doğru sık yapılan hata karşılaştırması** ve gerçek hayat kullanım alanları (`print()`'ten OOP, SQLite, Comprehensions, Decorator/Generator, Regex ve Algoritmalara kadar)
- **🐛 Bug Avı (10 Görev) & 📖 Hızlı Başvuru (18 Kart):** Gerçek hatalı Python kodlarını ayıkla, tüm konular için aranabilir kopya kağıdına tek tıkla ulaş
- **🎮 Oyun & Boss Arenası (5 Mini Proje):** Canlı Boss HP (Can) barı ile *Sayı Büyücüsü*, *Zindan Muhafızı*, *Veri Ejderhası*, *Şifre Kırıcı Golem* ve Final Boss *Kaos Lordu*
- **⚡ Hız Yarışı Modu:** 4 şıklı süreli Python testi; yanlış cevapta canın (`100 HP`) hasar yer, doğruda ekstra süre ve seri puanı kazanırsın
- **Oyun Mekaniği:** 7'şer soruluk **140 soruluk** quiz havuzu, 🔥 Günlük Seri, Günün Görevleri, Kombo bonus XP, 14 rozet, 🎉 zafer konfetisi ve 🔊 ses efektleri
- **Canlı Kod Editörü:** Satır numaralı, Tab girintili, `Ctrl+Enter` kısayollu Python editörü ve otomatik görev doğrulama
- **Türkçe Hata Rehberi:** `SyntaxError`, `NameError`, `IndentationError`, `TypeError` gibi hataları sade Türkçe açıklar ve çözüm ipucu verir
- **Konu Sonu Mini Quiz:** Anında geri bildirim ve açıklamalarla pekiştirme
- **XP, Seviye ve Rozetler:** İlerleme `data/ilerleme.json` dosyasında saklanır
- **Serbest Kod Alanı:** Hazır şablonlarla özgürce Python deneme modu

## Nasıl Çalıştırılır?
Harici bir paket kurmana gerek yok; yalnızca Python 3 yeterlidir:

```powershell
python src/app.py
```

Ardından tarayıcında şu adresi aç:
- http://127.0.0.1:8000

Farklı bir port kullanmak istersen:

```powershell
python src/app.py --port 8080
```

## Testleri Çalıştırma

```powershell
python src/test_pyss.py
```

## Proje Yapısı
- `data/dersler.json` — Ders anlatımları, kod görevleri, ipuçları ve quiz soruları
- `data/ilerleme.json` — Kullanıcının XP, seviye, rozet ve taslak kod kayıtları
- `src/app.py` — Web sunucusu ve API uç noktaları
- `src/kod_calistirici.py` — Zaman aşımı ve güvenlik korumalı Python kod çalıştırıcı
- `src/hata_rehberi.py` — Python hatalarını Türkçeye çeviren rehber
- `src/ilerleme.py` — XP, seviye ve rozet yöneticisi
- `src/web/` — Tarayıcı arayüzü (`index.html`, `styles.css`, `app.js`)
- `src/test_pyss.py` — Otomatik birim ve API testleri
