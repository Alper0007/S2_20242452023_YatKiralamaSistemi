-- Velaris Yacht Charter Yönetim Sistemi
-- SQLite şeması, örnek veriler ve temel sorgular

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS musteriler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad TEXT NOT NULL,
    telefon TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    tc_no TEXT
);

CREATE TABLE IF NOT EXISTS yatlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad TEXT NOT NULL,
    model TEXT NOT NULL,
    kapasite INTEGER NOT NULL CHECK (kapasite > 0),
    gunluk_ucret REAL NOT NULL CHECK (gunluk_ucret > 0),
    liman TEXT NOT NULL,
    durum TEXT NOT NULL DEFAULT 'Müsait'
);

CREATE TABLE IF NOT EXISTS rezervasyonlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    musteri_id INTEGER NOT NULL,
    yat_id INTEGER NOT NULL,
    baslangic TEXT NOT NULL,
    bitis TEXT NOT NULL,
    toplam_tutar REAL NOT NULL,
    durum TEXT NOT NULL DEFAULT 'Onaylandı',
    FOREIGN KEY (musteri_id) REFERENCES musteriler(id) ON DELETE CASCADE,
    FOREIGN KEY (yat_id) REFERENCES yatlar(id) ON DELETE CASCADE
);

INSERT INTO yatlar (ad, model, kapasite, gunluk_ucret, liman, durum) VALUES
('Aurora', 'Sunseeker 76 Yacht', 12, 64000, 'Bodrum', 'Müsait'),
('Poseidon', 'Azimut 68', 10, 52000, 'Göcek', 'Müsait'),
('Zefir', 'Beneteau Oceanis 46.1', 8, 18500, 'Çeşme', 'Bakımda'),
('Meltem', 'Lagoon 50 Katamaran', 10, 29500, 'Marmaris', 'Müsait');

INSERT INTO musteriler (ad_soyad, telefon, email, tc_no) VALUES
('Deniz Yılmaz', '05321234567', 'deniz@example.com', '12345678901'),
('Selin Kaya', '05437654321', 'selin@example.com', '98765432109'),
('Mert Aydın', '05551112233', 'mert@example.com', NULL);

INSERT INTO rezervasyonlar (musteri_id, yat_id, baslangic, bitis, toplam_tutar, durum) VALUES
(1, 1, '2026-12-12', '2026-12-15', 192000, 'Onaylandı'),
(2, 2, '2026-12-20', '2026-12-22', 104000, 'Onaylandı'),
(3, 4, '2027-01-05', '2027-01-08', 88500, 'Beklemede');

-- Tüm rezervasyonları müşteri ve yat adıyla listeleme
SELECT r.id, m.ad_soyad AS musteri, y.ad AS yat,
       r.baslangic, r.bitis, r.toplam_tutar, r.durum
FROM rezervasyonlar r
JOIN musteriler m ON m.id = r.musteri_id
JOIN yatlar y ON y.id = r.yat_id
ORDER BY r.baslangic DESC;

-- Onaylı rezervasyon geliri
SELECT COALESCE(SUM(toplam_tutar), 0) AS toplam_gelir
FROM rezervasyonlar
WHERE durum = 'Onaylandı';

-- Belirli bir yatın dolu olduğu tarih aralıkları
SELECT baslangic, bitis
FROM rezervasyonlar
WHERE yat_id = 1 AND durum != 'İptal'
ORDER BY baslangic;

-- Müşteri başına rezervasyon sayısı
SELECT m.ad_soyad, COUNT(r.id) AS rezervasyon_sayisi
FROM musteriler m
LEFT JOIN rezervasyonlar r ON r.musteri_id = m.id
GROUP BY m.id, m.ad_soyad;

-- Yat doluluk özeti
SELECT y.ad, COUNT(r.id) AS rezervasyon_sayisi,
       COALESCE(SUM(r.toplam_tutar), 0) AS toplam_gelir
FROM yatlar y
LEFT JOIN rezervasyonlar r ON r.yat_id = y.id
GROUP BY y.id, y.ad;
