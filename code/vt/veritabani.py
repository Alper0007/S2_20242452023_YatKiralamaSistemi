import sqlite3
from pathlib import Path
from datetime import date


class VeriTabani:
    """Uygulamadaki tüm SQL işlemlerini tek noktada toplayan sınıf."""

    def __init__(self, db_yolu=None):
        if db_yolu is None:
            db_yolu = Path(__file__).resolve().parent.parent / "velaris.db"
        self.db_yolu = str(db_yolu)
        self.baglanti = sqlite3.connect(self.db_yolu)
        self.baglanti.row_factory = sqlite3.Row
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        self.tablolari_olustur()
        self.ornek_verileri_ekle()

    def tablolari_olustur(self):
        with self.baglanti:
            self.baglanti.executescript("""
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
            """)

    def ornek_verileri_ekle(self):
        with self.baglanti:
            if self.baglanti.execute("SELECT COUNT(*) FROM yatlar").fetchone()[0] == 0:
                self.baglanti.executemany(
                    "INSERT INTO yatlar (ad, model, kapasite, gunluk_ucret, liman, durum) VALUES (?,?,?,?,?,?)",
                    [
                        ("Aurora", "Sunseeker 76 Yacht", 12, 64000, "Bodrum", "Müsait"),
                        ("Poseidon", "Azimut 68", 10, 52000, "Göcek", "Müsait"),
                        ("Zefir", "Beneteau Oceanis 46.1", 8, 18500, "Çeşme", "Bakımda"),
                        ("Meltem", "Lagoon 50 Katamaran", 10, 29500, "Marmaris", "Müsait"),
                    ],
                )
            if self.baglanti.execute("SELECT COUNT(*) FROM musteriler").fetchone()[0] == 0:
                self.baglanti.executemany(
                    "INSERT INTO musteriler (ad_soyad, telefon, email, tc_no) VALUES (?,?,?,?)",
                    [
                        ("Deniz Yılmaz", "05321234567", "deniz@example.com", "12345678901"),
                        ("Selin Kaya", "05437654321", "selin@example.com", "98765432109"),
                        ("Mert Aydın", "05551112233", "mert@example.com", ""),
                    ],
                )
            if self.baglanti.execute("SELECT COUNT(*) FROM rezervasyonlar").fetchone()[0] == 0:
                self.baglanti.executemany(
                    "INSERT INTO rezervasyonlar (musteri_id, yat_id, baslangic, bitis, toplam_tutar, durum) VALUES (?,?,?,?,?,?)",
                    [
                        (1, 1, "2026-12-12", "2026-12-15", 192000, "Onaylandı"),
                        (2, 2, "2026-12-20", "2026-12-22", 104000, "Onaylandı"),
                        (3, 4, "2027-01-05", "2027-01-08", 88500, "Beklemede"),
                    ],
                )

    # ---------- Yat işlemleri ----------
    def yatlari_listele(self):
        return self.baglanti.execute("SELECT * FROM yatlar ORDER BY ad").fetchall()

    def yat_ekle(self, yat):
        with self.baglanti:
            cur = self.baglanti.execute(
                "INSERT INTO yatlar (ad, model, kapasite, gunluk_ucret, liman, durum) VALUES (?,?,?,?,?,?)",
                (yat.ad, yat.model, yat.kapasite, yat.gunluk_ucret, yat.liman, yat.durum),
            )
            return cur.lastrowid

    def yat_guncelle(self, yat_id, yat):
        with self.baglanti:
            self.baglanti.execute(
                "UPDATE yatlar SET ad=?, model=?, kapasite=?, gunluk_ucret=?, liman=?, durum=? WHERE id=?",
                (yat.ad, yat.model, yat.kapasite, yat.gunluk_ucret, yat.liman, yat.durum, yat_id),
            )

    def yat_sil(self, yat_id):
        with self.baglanti:
            self.baglanti.execute("DELETE FROM yatlar WHERE id=?", (yat_id,))

    def yat_getir(self, yat_id):
        return self.baglanti.execute("SELECT * FROM yatlar WHERE id=?", (yat_id,)).fetchone()

    # ---------- Müşteri işlemleri ----------
    def musterileri_listele(self):
        return self.baglanti.execute("SELECT * FROM musteriler ORDER BY ad_soyad").fetchall()

    def musteri_ekle(self, musteri):
        with self.baglanti:
            cur = self.baglanti.execute(
                "INSERT INTO musteriler (ad_soyad, telefon, email, tc_no) VALUES (?,?,?,?)",
                (musteri.ad_soyad, musteri.telefon, musteri.email, musteri.tc_no),
            )
            return cur.lastrowid

    def musteri_guncelle(self, musteri_id, musteri):
        with self.baglanti:
            self.baglanti.execute(
                "UPDATE musteriler SET ad_soyad=?, telefon=?, email=?, tc_no=? WHERE id=?",
                (musteri.ad_soyad, musteri.telefon, musteri.email, musteri.tc_no, musteri_id),
            )

    def musteri_sil(self, musteri_id):
        with self.baglanti:
            self.baglanti.execute("DELETE FROM musteriler WHERE id=?", (musteri_id,))

    def musteri_getir(self, musteri_id):
        return self.baglanti.execute("SELECT * FROM musteriler WHERE id=?", (musteri_id,)).fetchone()

    # ---------- Rezervasyon işlemleri ----------
    def rezervasyonlari_listele(self):
        return self.baglanti.execute("""
            SELECT r.*, m.ad_soyad AS musteri, y.ad AS yat
            FROM rezervasyonlar r
            JOIN musteriler m ON m.id = r.musteri_id
            JOIN yatlar y ON y.id = r.yat_id
            ORDER BY r.baslangic DESC
        """).fetchall()

    def rezervasyon_ekle(self, rezervasyon, gunluk_ucret):
        with self.baglanti:
            cur = self.baglanti.execute(
                "INSERT INTO rezervasyonlar (musteri_id, yat_id, baslangic, bitis, toplam_tutar, durum) VALUES (?,?,?,?,?,?)",
                (rezervasyon.musteri_id, rezervasyon.yat_id,
                 rezervasyon.baslangic.strftime("%Y-%m-%d"),
                 rezervasyon.bitis.strftime("%Y-%m-%d"),
                 rezervasyon.toplam_tutar(gunluk_ucret), rezervasyon.durum),
            )
            return cur.lastrowid

    def rezervasyon_guncelle(self, rez_id, rezervasyon, gunluk_ucret):
        with self.baglanti:
            self.baglanti.execute(
                "UPDATE rezervasyonlar SET musteri_id=?, yat_id=?, baslangic=?, bitis=?, toplam_tutar=?, durum=? WHERE id=?",
                (rezervasyon.musteri_id, rezervasyon.yat_id,
                 rezervasyon.baslangic.strftime("%Y-%m-%d"),
                 rezervasyon.bitis.strftime("%Y-%m-%d"),
                 rezervasyon.toplam_tutar(gunluk_ucret), rezervasyon.durum, rez_id),
            )

    def rezervasyon_sil(self, rez_id):
        with self.baglanti:
            self.baglanti.execute("DELETE FROM rezervasyonlar WHERE id=?", (rez_id,))

    def rezervasyon_getir(self, rez_id):
        return self.baglanti.execute("SELECT * FROM rezervasyonlar WHERE id=?", (rez_id,)).fetchone()

    def rezervasyon_cakismasi_var_mi(self, yat_id, baslangic, bitis, hariç_id=None):
        sorgu = """SELECT COUNT(*) FROM rezervasyonlar
                   WHERE yat_id=? AND durum != 'İptal'
                   AND NOT (bitis <= ? OR baslangic >= ?)"""
        params = [yat_id, baslangic, bitis]
        if hariç_id:
            sorgu += " AND id != ?"
            params.append(hariç_id)
        return self.baglanti.execute(sorgu, params).fetchone()[0] > 0

    def istatistikler(self):
        musteri = self.baglanti.execute("SELECT COUNT(*) FROM musteriler").fetchone()[0]
        yat = self.baglanti.execute("SELECT COUNT(*) FROM yatlar").fetchone()[0]
        rez = self.baglanti.execute("SELECT COUNT(*) FROM rezervasyonlar").fetchone()[0]
        gelir = self.baglanti.execute(
            "SELECT COALESCE(SUM(toplam_tutar),0) FROM rezervasyonlar WHERE durum='Onaylandı'"
        ).fetchone()[0]
        musait = self.baglanti.execute("SELECT COUNT(*) FROM yatlar WHERE durum='Müsait'").fetchone()[0]
        onayli = self.baglanti.execute("SELECT COUNT(*) FROM rezervasyonlar WHERE durum='Onaylandı'").fetchone()[0]
        return {"musteri": musteri, "yat": yat, "rezervasyon": rez, "gelir": gelir,
                "musait": musait, "onayli": onayli}

    def yat_gelirleri(self):
        return self.baglanti.execute("""
            SELECT y.ad AS ad,
                   COALESCE(SUM(CASE WHEN r.durum='Onaylandı' THEN r.toplam_tutar END), 0) AS gelir
            FROM yatlar y
            LEFT JOIN rezervasyonlar r ON r.yat_id = y.id
            GROUP BY y.id, y.ad
            ORDER BY gelir DESC
        """).fetchall()

    def yaklasan_rezervasyonlar(self, limit=8):
        bugun = date.today().strftime("%Y-%m-%d")
        return self.baglanti.execute("""
            SELECT r.baslangic, r.bitis, m.ad_soyad AS musteri, y.ad AS yat, r.durum
            FROM rezervasyonlar r
            JOIN musteriler m ON m.id=r.musteri_id
            JOIN yatlar y ON y.id=r.yat_id
            WHERE r.bitis >= ?
            ORDER BY r.baslangic LIMIT ?
        """, (bugun, limit)).fetchall()

    def kapat(self):
        self.baglanti.close()
