class Yat:
    """Yat kiralama işlemlerinde kullanılan yat modeli."""

    def __init__(self, ad: str, model: str, kapasite: int,
                 gunluk_ucret: float, liman: str, durum: str = "Müsait"):
        self.ad = ad
        self.model = model
        self.kapasite = kapasite
        self.gunluk_ucret = gunluk_ucret
        self.liman = liman
        self.durum = durum

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, value):
        value = (value or "").strip()
        if len(value) < 2:
            raise ValueError("Yat adı en az 2 karakter olmalıdır.")
        self._ad = value

    @property
    def kapasite(self):
        return self._kapasite

    @kapasite.setter
    def kapasite(self, value):
        try:
            value = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Kapasite sayı olmalıdır.") from exc
        if not 1 <= value <= 100:
            raise ValueError("Kapasite 1-100 arasında olmalıdır.")
        self._kapasite = value

    @property
    def gunluk_ucret(self):
        return self._gunluk_ucret

    @gunluk_ucret.setter
    def gunluk_ucret(self, value):
        try:
            value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Günlük ücret sayı olmalıdır.") from exc
        if value <= 0:
            raise ValueError("Günlük ücret sıfırdan büyük olmalıdır.")
        self._gunluk_ucret = value

    def __str__(self):
        return f"{self.ad} ({self.model})"
