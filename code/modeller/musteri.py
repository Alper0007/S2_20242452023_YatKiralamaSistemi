from .kisi import Kisi


class Musteri(Kisi):
    """Kisi sınıfından türeyen müşteri modeli."""

    def __init__(self, ad_soyad: str, telefon: str, email: str, tc_no: str = ""):
        super().__init__(ad_soyad, telefon)
        self.email = email
        self.tc_no = tc_no

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        value = (value or "").strip()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Geçerli bir e-posta adresi giriniz.")
        self._email = value

    @property
    def tc_no(self):
        return self._tc_no

    @tc_no.setter
    def tc_no(self, value):
        value = (value or "").strip()
        if value and (not value.isdigit() or len(value) != 11):
            raise ValueError("TC kimlik no 11 haneli olmalıdır.")
        self._tc_no = value

    def __str__(self):
        return f"{self.ad_soyad} - {self.email}"
