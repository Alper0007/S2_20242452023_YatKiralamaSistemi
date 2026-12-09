class Kisi:
    """Müşteri ve benzeri kişiler için temel sınıf."""

    def __init__(self, ad_soyad: str, telefon: str):
        self.ad_soyad = ad_soyad
        self.telefon = telefon

    @property
    def ad_soyad(self):
        return self._ad_soyad

    @ad_soyad.setter
    def ad_soyad(self, value):
        value = (value or "").strip()
        if len(value) < 3:
            raise ValueError("Ad soyad en az 3 karakter olmalıdır.")
        self._ad_soyad = value

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, value):
        value = (value or "").strip()
        temiz = value.replace(" ", "").replace("-", "")
        if not temiz.isdigit() or len(temiz) < 10:
            raise ValueError("Telefon en az 10 haneli olmalıdır.")
        self._telefon = value

    def __str__(self):
        return f"{self.ad_soyad} ({self.telefon})"
