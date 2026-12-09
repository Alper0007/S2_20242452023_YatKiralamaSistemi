from datetime import datetime


class Rezervasyon:
    """İki tarih arasındaki kiralama kaydını temsil eder."""

    def __init__(self, musteri_id: int, yat_id: int, baslangic: str,
                 bitis: str, durum: str = "Onaylandı"):
        self.musteri_id = int(musteri_id)
        self.yat_id = int(yat_id)
        self.baslangic = baslangic
        self.bitis = bitis
        self.durum = durum

    @property
    def baslangic(self):
        return self._baslangic

    @baslangic.setter
    def baslangic(self, value):
        try:
            self._baslangic = datetime.strptime(value.strip(), "%Y-%m-%d")
        except (ValueError, AttributeError) as exc:
            raise ValueError("Başlangıç tarihi YYYY-AA-GG biçiminde olmalıdır.") from exc

    @property
    def bitis(self):
        return self._bitis

    @bitis.setter
    def bitis(self, value):
        try:
            self._bitis = datetime.strptime(value.strip(), "%Y-%m-%d")
        except (ValueError, AttributeError) as exc:
            raise ValueError("Bitiş tarihi YYYY-AA-GG biçiminde olmalıdır.") from exc

    @property
    def gun_sayisi(self):
        fark = (self._bitis - self._baslangic).days
        if fark <= 0:
            raise ValueError("Bitiş tarihi başlangıçtan sonra olmalıdır.")
        return fark

    def toplam_tutar(self, gunluk_ucret: float) -> float:
        return self.gun_sayisi * float(gunluk_ucret)
