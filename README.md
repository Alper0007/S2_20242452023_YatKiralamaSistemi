# Velaris — Yacht Charter Yönetim Sistemi

## Proje Bilgileri

| Alan | Bilgi |
|---|---|
| Proje adı | Velaris Yacht Charter Yönetim Sistemi |
| Ders | MBP 207 Görsel Programlama |
| Grup | Section 2 / Grup 07 |
| Grup üyeleri | Ad Soyad 1 (Section 2), Ad Soyad 2 (Section 2), Ad Soyad 3 (Section 2) |
| GitHub deposu | https://github.com/kullanici/velaris-yacht-charter |

> Teslimden önce grup numarası, üye adları, section bilgileri ve GitHub bağlantısı kendi grubunuzla güncellenmelidir.

## Projenin Amacı

Velaris, yat kiralama işletmelerinin yat filosunu, müşterilerini ve rezervasyonlarını tek bir masaüstü uygulamasından yönetmesini sağlar. Uygulama; yat ekleme/güncelleme/silme, müşteri yönetimi, tarih aralığına göre rezervasyon oluşturma, toplam kiralama bedelini otomatik hesaplama ve rezervasyon çakışmalarını engelleme özelliklerini sunar.

## Kullanılan Teknolojiler

- Python 3.10+
- Tkinter / ttk (GUI)
- SQLite (veri tabanı)
- Nesne yönelimli programlama (kalıtım, kapsülleme, property)
- Katmanlı mimari: arayüz, iş mantığı, veri erişimi

## Kurulum ve Çalıştırma

1. Bilgisayarda Python 3.10 veya üzeri kurulu olmalıdır.
2. Zip dosyasını çıkarın.
3. PyCharm'da `code` klasörünü açın.
4. Gerekli paketler için terminalde `pip install -r requirements.txt` çalıştırın. Proje yalnızca standart kütüphaneleri kullanır; harici paket gerekmez.
5. `main.py` dosyasını sağ tıklayıp **Run 'main'** seçeneğine basın.
6. Uygulama ilk açılışta `velaris.db` dosyasını ve örnek kayıtları otomatik oluşturur.

Alternatif terminal komutu:

```bash
cd code
python main.py
```

## Kullanım

- **Genel Bakış:** Yat, müşteri, rezervasyon sayıları ve onaylı rezervasyon geliri görüntülenir.
- **Yat Filosu:** Yat ekleme, listeleme, güncelleme ve silme işlemleri yapılır.
- **Müşteriler:** Müşteri ekleme, listeleme, güncelleme ve silme işlemleri yapılır.
- **Rezervasyonlar:** Müşteri ve yat seçilir, tarih aralığı girilir, toplam tutar hesaplanır ve kayıt oluşturulur. Aynı yat için çakışan tarih aralığında ikinci rezervasyon engellenir.

Tarih formatı: `YYYY-AA-GG` (örn. `2026-12-21`).

## Dosya Yapısı

```text
code/
├── main.py
├── requirements.txt
├── velaris.db
├── modeller/
│   ├── kisi.py
│   ├── musteri.py
│   ├── yat.py
│   └── rezervasyon.py
├── vt/
│   └── veritabani.py
└── arayuz/
    └── ana_pencere.py
```

- `modeller/`: İş mantığı sınıfları ve doğrulamalar.
- `vt/veritabani.py`: Tüm SQL işlemlerini toplayan veri erişim sınıfı.
- `arayuz/ana_pencere.py`: Tkinter tabanlı, kenar menülü ve dört sayfalı masaüstü arayüzü (takvim seçici, arama, sıralama).

## Veri Tabanı Tasarımı

Üç tablo ve iki foreign key ilişkisi bulunur:

- `musteriler`: Müşteri bilgileri.
- `yatlar`: Yat filosu ve günlük kiralama ücretleri.
- `rezervasyonlar`: Müşteri ve yat tablolarına bağlı rezervasyon kayıtları, tarih aralığı ve toplam tutar.

Tüm sorgular parametreli olarak hazırlanmıştır. Tablo oluşturma, örnek veriler ve temel sorgular `veritabani.sql` dosyasındadır.

## Görev Dağılımı

| Üye | Sorumluluk |
|---|---|
| Ad Soyad 1 | `Kisi`, `Musteri` sınıfları ve müşteri yönetimi arayüzü |
| Ad Soyad 2 | `Yat` sınıfı, yat filosu arayüzü ve doğrulamalar |
| Ad Soyad 3 | `Rezervasyon`, `VeriTabani` sınıfları ve rezervasyon arayüzü |

> Her üye en az bir iş mantığı sınıfından sorumlu olacak şekilde kendi adını ve GitHub kullanıcı adını yazmalıdır. Commit geçmişi bu tabloyla uyumlu olmalıdır.

## Yapay Zekâ Kullanım Beyanı

Bu projede yapay zekâ araçlarından **ChatGPT / Claude** yardımıyla yararlanılmıştır. Kullanım alanları:

- Arayüz (GUI) tasarımı ve Tkinter widget yerleşimi,
- OOP sınıf iskeletleri, property tabanlı doğrulamalar ve hata mesajları,
- SQLite şema tasarımı, parametreli sorgular ve rezervasyon çakışma kontrolü,
- README, UML sınıf diyagramı ve ekran görüntüsü açıklamalarının hazırlanması.

Üretilen kodlar grup tarafından incelenmiş, çalıştırılmış ve sunumda açıklanabilir hâle getirilmiştir. Proje tesliminden önce her üye kendi sorumluluğundaki sınıfları satır satır incelemelidir.

## Teslim Notları

- Zip adı: `S2_G07_YatKiralama.zip` (kendi section ve grup numaranızla değiştirin).
- `commit_gecmisi.pdf`, teslim günü GitHub deposunun **Commits** ve **Insights → Contributors** sayfalarından alınmalıdır.
- GitHub deposu public olmalı ve tüm grup üyelerinin anlamlı commit'leri bulunmalıdır.
- Teslimden önce zip'i başka bir bilgisayarda açıp `main.py` ile çalıştırarak test edin.
