import calendar
import sqlite3
import tkinter as tk
from datetime import date, datetime
from tkinter import ttk, messagebox

from modeller import Musteri, Yat, Rezervasyon
from vt import VeriTabani

NAVY = "#0E1624"
NAVY2 = "#1B2638"
TEAL = "#1E5A57"
TEAL_D = "#154644"
GOLD = "#B8975A"
GOLD_D = "#9E7F45"
BG = "#F7F4EE"
WHITE = "#FFFFFF"
TEXT = "#0E1624"
MUTED = "#8A8577"
BORDER = "#E6E0D4"
RED = "#9B2C2C"
RED_BG = "#F8E9E6"
RED_BG_D = "#F0D4CE"
GREEN = "#2F7D5B"
ORANGE = "#B7791F"
BLUE = "#2C5282"
GHOST = "#EFEAE0"
GHOST_D = "#E3DDD0"

F_BODY = ("Segoe UI", 10)
F_SMALL = ("Segoe UI", 9)
F_BOLD = ("Segoe UI", 10, "bold")
F_H1 = ("Georgia", 26)
F_H2 = ("Georgia", 14, "bold")
F_BIG = ("Georgia", 28)
F_NAV = ("Segoe UI", 11)

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
DURUM_TAG = {"Müsait": "ok", "Onaylandı": "ok", "Bakımda": "warn",
             "Beklemede": "warn", "Kirada": "info", "İptal": "bad"}
SAYFALAR = [
    ("panel", "Genel Bakış", "Filonuzun ve rezervasyonlarınızın anlık özeti."),
    ("yat", "Yat Filosu", "Yat kayıtlarını ekleyin, güncelleyin veya filodan çıkarın."),
    ("musteri", "Müşteriler", "Müşteri bilgilerini yönetin; rezervasyonlarda anında kullanın."),
    ("rez", "Rezervasyonlar", "Tarih aralığı seçin; tutar ve çakışma kontrolü otomatik yapılır."),
]


def tl(deger):
    return f"₺{float(deger):,.0f}".replace(",", ".")


class Dugme(tk.Label):
    """Üzerine gelince renk değiştiren düz buton."""

    def __init__(self, parent, text, command, bg=TEAL, fg=WHITE, hover=TEAL_D):
        super().__init__(parent, text=text, bg=bg, fg=fg, font=F_BOLD,
                         cursor="hand2", pady=10, padx=14)
        self._bg, self._hover, self._command = bg, hover, command
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))
        self.bind("<Button-1>", lambda e: self._command())


class TakvimPenceresi(tk.Toplevel):
    def __init__(self, sahip, baslangic, secildi):
        super().__init__(sahip)
        self.title("Tarih Seç")
        self.configure(bg=WHITE, padx=14, pady=12)
        self.resizable(False, False)
        self.transient(sahip.winfo_toplevel())
        self.yil, self.ay = baslangic.year, baslangic.month
        self.secili = baslangic
        self.secildi = secildi
        self.geometry(f"+{sahip.winfo_rootx()}+{sahip.winfo_rooty() + sahip.winfo_height() + 4}")
        ust = tk.Frame(self, bg=WHITE)
        ust.pack(fill="x", pady=(0, 8))
        for metin, yon, taraf in (("◀", -1, "left"), ("▶", 1, "right")):
            d = tk.Label(ust, text=metin, bg=WHITE, fg=TEAL, font=F_BOLD, cursor="hand2", padx=10)
            d.pack(side=taraf)
            d.bind("<Button-1>", lambda e, y=yon: self.ay_degistir(y))
        self.baslik = tk.Label(ust, bg=WHITE, fg=NAVY, font=F_H2)
        self.baslik.pack()
        self.govde = tk.Frame(self, bg=WHITE)
        self.govde.pack()
        self.ciz()
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass

    def ciz(self):
        for w in self.govde.winfo_children():
            w.destroy()
        self.baslik.config(text=f"{AYLAR[self.ay - 1]} {self.yil}")
        for i, g in enumerate(["Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz"]):
            tk.Label(self.govde, text=g, bg=WHITE, fg=MUTED, font=F_SMALL, width=4).grid(row=0, column=i, pady=(0, 4))
        bugun = date.today()
        for r, hafta in enumerate(calendar.Calendar(0).monthdayscalendar(self.yil, self.ay), start=1):
            for c, gun in enumerate(hafta):
                if gun == 0:
                    continue
                gun_tarihi = date(self.yil, self.ay, gun)
                aktif = gun_tarihi == self.secili
                renk = TEAL if aktif else WHITE
                yazi = WHITE if aktif else (GOLD_D if gun_tarihi == bugun else TEXT)
                b = tk.Label(self.govde, text=str(gun), width=4, pady=5, bg=renk, fg=yazi,
                             font=F_BODY, cursor="hand2")
                b.grid(row=r, column=c, padx=1, pady=1)
                b.bind("<Button-1>", lambda e, g=gun: self.sec(g))
                if not aktif:
                    b.bind("<Enter>", lambda e, w=b: w.config(bg=GHOST))
                    b.bind("<Leave>", lambda e, w=b: w.config(bg=WHITE))

    def ay_degistir(self, yon):
        self.ay += yon
        if self.ay == 0:
            self.ay, self.yil = 12, self.yil - 1
        elif self.ay == 13:
            self.ay, self.yil = 1, self.yil + 1
        self.ciz()

    def sec(self, gun):
        self.secildi(date(self.yil, self.ay, gun).strftime("%Y-%m-%d"))
        self.destroy()


class TarihEntry(tk.Frame):
    """Takvim butonlu tarih giriş alanı (YYYY-AA-GG)."""

    def __init__(self, parent, degisti=None):
        super().__init__(parent, bg=WHITE, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=TEAL)
        self.var = tk.StringVar()
        self.entry = tk.Entry(self, textvariable=self.var, relief="flat", bg=WHITE, fg=TEXT,
                              font=F_BODY, insertbackground=TEXT)
        self.entry.pack(side="left", fill="x", expand=True, padx=8, ipady=6)
        btn = tk.Label(self, text="▾", bg=WHITE, fg=TEAL, cursor="hand2", font=F_BODY, padx=8)
        btn.pack(side="right")
        btn.bind("<Button-1>", lambda e: self.ac())
        if degisti:
            self.var.trace_add("write", lambda *a: degisti())

    def get(self):
        return self.var.get().strip()

    def ayarla(self, deger):
        self.var.set(deger)

    def temizle(self):
        self.var.set("")

    def ac(self):
        try:
            baslangic = datetime.strptime(self.get(), "%Y-%m-%d").date()
        except ValueError:
            baslangic = date.today()
        TakvimPenceresi(self, baslangic, self.ayarla)


class AnaPencere(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Velaris | Yacht Charter")
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(1320, sw - 80), min(820, sh - 100)
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{max((sh - h) // 2 - 20, 0)}")
        self.minsize(min(1100, w), min(700, h))
        self.configure(bg=BG)
        self.db = VeriTabani()
        self.yat_map, self.musteri_map = {}, {}
        self.secili_yat_id = self.secili_musteri_id = self.secili_rez_id = None
        self.grafik_veri = []
        self._toast_job = None
        self.stil_ayarla()
        self.iskelet_kur()
        self.verileri_yenile()
        self.sayfa_goster("panel")
        self.protocol("WM_DELETE_WINDOW", self.kapat)

    def kapat(self):
        self.db.kapat()
        self.destroy()

    # ---------- Stil ve ortak bileşenler ----------
    def stil_ayarla(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=TEXT,
                     rowheight=38, borderwidth=0, font=F_BODY)
        st.configure("Treeview.Heading", background=NAVY, foreground=WHITE, font=F_BOLD,
                     padding=(10, 10), borderwidth=0, relief="flat")
        st.map("Treeview.Heading", background=[("active", NAVY2)])
        st.map("Treeview", background=[("selected", "#EFE6D2")], foreground=[("selected", NAVY)])
        st.configure("Vertical.TScrollbar", background=GHOST_D, troughcolor=BG, borderwidth=0, arrowsize=14)
        st.configure("TCombobox", fieldbackground=WHITE, background=WHITE, padding=6,
                     bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, arrowcolor=TEAL)
        st.map("TCombobox", fieldbackground=[("readonly", WHITE)], bordercolor=[("focus", TEAL)])
        self.option_add("*TCombobox*Listbox.font", F_BODY)
        self.option_add("*TCombobox*Listbox.selectBackground", TEAL)

    def kart(self, parent):
        return tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground=BORDER)

    def form_baslik(self, parent, baslik, aciklama):
        tk.Label(parent, text=baslik, bg=WHITE, fg=NAVY, font=F_H2, anchor="w").pack(fill="x", padx=18, pady=(18, 2))
        tk.Label(parent, text=aciklama, bg=WHITE, fg=MUTED, font=F_SMALL, anchor="w",
                 justify="left", wraplength=270).pack(fill="x", padx=18)
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=18, pady=(12, 2))

    def alan(self, parent, etiket):
        tk.Label(parent, text=etiket, bg=WHITE, fg=MUTED, font=F_SMALL, anchor="w").pack(fill="x", padx=18, pady=(10, 3))
        kutu = tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground=BORDER, highlightcolor=TEAL)
        kutu.pack(fill="x", padx=18)
        e = tk.Entry(kutu, relief="flat", bg=WHITE, fg=TEXT, font=F_BODY, insertbackground=TEXT)
        e.pack(fill="x", padx=8, ipady=6)
        return e

    def secim(self, parent, etiket, degerler):
        tk.Label(parent, text=etiket, bg=WHITE, fg=MUTED, font=F_SMALL, anchor="w").pack(fill="x", padx=18, pady=(10, 3))
        cb = ttk.Combobox(parent, values=degerler, state="readonly", font=F_BODY)
        cb.pack(fill="x", padx=18)
        return cb

    def buton_blogu(self, parent, ekle, guncelle, sil, temizle):
        b = tk.Frame(parent, bg=WHITE)
        b.pack(side="bottom", fill="x", padx=15, pady=(8, 16))
        b.grid_columnconfigure((0, 1), weight=1, uniform="b")
        Dugme(b, "Ekle", ekle).grid(row=0, column=0, sticky="ew", padx=3, pady=3)
        Dugme(b, "Güncelle", guncelle, GOLD, NAVY, GOLD_D).grid(row=0, column=1, sticky="ew", padx=3, pady=3)
        Dugme(b, "Sil", sil, RED_BG, RED, RED_BG_D).grid(row=1, column=0, sticky="ew", padx=3, pady=3)
        Dugme(b, "Temizle", temizle, GHOST, NAVY, GHOST_D).grid(row=1, column=1, sticky="ew", padx=3, pady=3)

    def arama_cubugu(self, parent, yenile):
        cubuk = tk.Frame(parent, bg=BG)
        cubuk.pack(fill="x")
        kutu = tk.Frame(cubuk, bg=WHITE, highlightthickness=1, highlightbackground=BORDER, highlightcolor=TEAL)
        kutu.pack(side="left")
        tk.Label(kutu, text="ARA", bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(10, 0))
        var = tk.StringVar()
        tk.Entry(kutu, textvariable=var, relief="flat", bg=WHITE, fg=TEXT, font=F_BODY, width=32,
                 insertbackground=TEXT).pack(side="left", padx=8, ipady=6)
        var.trace_add("write", lambda *a: yenile())
        sayac = tk.Label(cubuk, text="", bg=BG, fg=MUTED, font=F_SMALL)
        sayac.pack(side="right")
        return var, sayac, cubuk

    def tablo(self, parent, kolonlar, genislikler):
        cerceve = tk.Frame(parent, bg=WHITE)
        cerceve.pack(fill="both", expand=True, padx=1, pady=1)
        cerceve.grid_rowconfigure(0, weight=1)
        cerceve.grid_columnconfigure(0, weight=1)
        tree = ttk.Treeview(cerceve, columns=kolonlar, show="headings", selectmode="browse")
        for k, g in zip(kolonlar, genislikler):
            tree.heading(k, text=k.upper(), anchor="w", command=lambda c=k, t=tree: self.sirala(t, c, False))
            tree.column(k, width=g, minwidth=50, anchor="w", stretch=(k != "ID"))
        sb = ttk.Scrollbar(cerceve, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        tree.tag_configure("odd", background="#FBF9F5")
        tree.tag_configure("ok", foreground=GREEN)
        tree.tag_configure("warn", foreground=ORANGE)
        tree.tag_configure("bad", foreground=RED)
        tree.tag_configure("info", foreground=BLUE)
        return tree

    def sirala(self, tree, kolon, ters):
        def anahtar(v):
            t = v.replace("₺", "").replace(".", "").replace(",", ".")
            try:
                return (0, float(t), "")
            except ValueError:
                return (1, 0, v.lower())
        ogeler = sorted(((tree.set(i, kolon), i) for i in tree.get_children("")),
                        key=lambda x: anahtar(x[0]), reverse=ters)
        for sira, (_, iid) in enumerate(ogeler):
            tree.move(iid, "", sira)
            etiketler = [t for t in tree.item(iid, "tags") if t != "odd"]
            if sira % 2:
                etiketler.append("odd")
            tree.item(iid, tags=tuple(etiketler))
        tree.heading(kolon, command=lambda: self.sirala(tree, kolon, not ters))

    def satirlari_yaz(self, tree, satirlar):
        for iid in tree.get_children(""):
            tree.delete(iid)
        for i, (iid, degerler, etiketler) in enumerate(satirlar):
            t = tuple(x for x in etiketler if x) + (("odd",) if i % 2 else ())
            tree.insert("", "end", iid=iid, values=degerler, tags=t)

    def bildir(self, mesaj, tur="ok"):
        renk = {"ok": GREEN, "hata": RED, "bilgi": TEAL}[tur]
        self.toast.config(text=f"✓  {mesaj}" if tur == "ok" else mesaj, bg=renk)
        self.toast.place(relx=1.0, rely=1.0, x=-32, y=-28, anchor="se")
        self.toast.lift()
        if self._toast_job:
            self.after_cancel(self._toast_job)
        self._toast_job = self.after(3200, self.toast.place_forget)

    def hata_goster(self, e):
        if isinstance(e, sqlite3.IntegrityError):
            mesaj = "Bu bilgilerle kayıtlı başka bir kayıt var (örn. e-posta tekrar ediyor)."
        else:
            mesaj = str(e)
        messagebox.showerror("İşlem tamamlanamadı", mesaj)

    # ---------- İskelet ----------
    def iskelet_kur(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        yan = tk.Frame(self, bg=NAVY, width=240)
        yan.grid(row=0, column=0, sticky="ns")
        yan.pack_propagate(False)
        tk.Label(yan, text="V", bg=NAVY, fg=GOLD, font=("Georgia", 34)).pack(pady=(30, 0))
        tk.Label(yan, text="V E L A R I S", bg=NAVY, fg=WHITE, font=("Georgia", 14)).pack(pady=(2, 0))
        tk.Frame(yan, bg=GOLD, height=1, width=36).pack(pady=8)
        tk.Label(yan, text="Y A C H T   C H A R T E R", bg=NAVY, fg=GOLD, font=("Segoe UI", 7)).pack(pady=(0, 30))
        self.nav = {}
        for anahtar, ad, _ in SAYFALAR:
            satir = tk.Frame(yan, bg=NAVY, cursor="hand2")
            satir.pack(fill="x", pady=1)
            bar = tk.Frame(satir, bg=NAVY, width=4)
            bar.pack(side="left", fill="y")
            lbl = tk.Label(satir, text=ad, bg=NAVY, fg="#9BA6B8", font=F_NAV, anchor="w", padx=22, pady=14)
            lbl.pack(side="left", fill="x", expand=True)
            for w in (satir, lbl):
                w.bind("<Button-1>", lambda e, a=anahtar: self.sayfa_goster(a))
                w.bind("<Enter>", lambda e, a=anahtar: self.nav_hover(a, True))
                w.bind("<Leave>", lambda e, a=anahtar: self.nav_hover(a, False))
            self.nav[anahtar] = (satir, bar, lbl)
        tk.Label(yan, text="●  Veritabanı bağlı", bg=NAVY, fg="#7AD3B2", font=F_SMALL).pack(side="bottom", pady=(0, 20))
        tk.Frame(yan, bg=NAVY2, height=1).pack(side="bottom", fill="x", padx=22, pady=12)

        ana = tk.Frame(self, bg=BG)
        ana.grid(row=0, column=1, sticky="nsew")
        ana.grid_columnconfigure(0, weight=1)
        ana.grid_rowconfigure(1, weight=1)
        ust = tk.Frame(ana, bg=BG)
        ust.grid(row=0, column=0, sticky="ew", padx=32, pady=(24, 8))
        sol = tk.Frame(ust, bg=BG)
        sol.pack(side="left")
        self.baslik_lbl = tk.Label(sol, bg=BG, fg=NAVY, font=F_H1, anchor="w")
        self.baslik_lbl.pack(anchor="w")
        self.alt_lbl = tk.Label(sol, bg=BG, fg=MUTED, font=F_BODY, anchor="w")
        self.alt_lbl.pack(anchor="w")
        bugun = date.today()
        tk.Label(ust, text=f"{bugun.day} {AYLAR[bugun.month - 1]} {bugun.year}", bg=WHITE, fg=NAVY,
                 font=F_BOLD, padx=16, pady=8, highlightthickness=1, highlightbackground=BORDER).pack(side="right")

        self.kapsayici = tk.Frame(ana, bg=BG)
        self.kapsayici.grid(row=1, column=0, sticky="nsew", padx=32, pady=(8, 24))
        self.kapsayici.grid_rowconfigure(0, weight=1)
        self.kapsayici.grid_columnconfigure(0, weight=1)
        self.sayfalar = {}
        for anahtar, _, _ in SAYFALAR:
            f = tk.Frame(self.kapsayici, bg=BG)
            f.grid(row=0, column=0, sticky="nsew")
            self.sayfalar[anahtar] = f
        self.toast = tk.Label(self, fg=WHITE, font=F_BOLD, padx=16, pady=12)
        self.panel_kur()
        self.yatlar_kur()
        self.musteriler_kur()
        self.rezervasyonlar_kur()

    def nav_hover(self, anahtar, icinde):
        if getattr(self, "aktif", None) == anahtar:
            return
        satir, bar, lbl = self.nav[anahtar]
        renk = NAVY2 if icinde else NAVY
        satir.config(bg=renk)
        lbl.config(bg=renk)

    def sayfa_goster(self, anahtar):
        self.aktif = anahtar
        for k, (satir, bar, lbl) in self.nav.items():
            aktif = k == anahtar
            satir.config(bg=NAVY2 if aktif else NAVY)
            lbl.config(bg=NAVY2 if aktif else NAVY, fg=WHITE if aktif else "#9BA6B8")
            bar.config(bg=GOLD if aktif else (NAVY2 if aktif else NAVY))
        for a, ad, aciklama in SAYFALAR:
            if a == anahtar:
                self.baslik_lbl.config(text=ad)
                self.alt_lbl.config(text=aciklama)
        self.sayfalar[anahtar].tkraise()
        if anahtar == "panel":
            self.panel_yenile()

    def verileri_yenile(self):
        self.yatlari_yukle()
        self.musterileri_yukle()
        self.rezervasyonlari_yukle()
        self.panel_yenile()

    # ---------- Genel Bakış ----------
    def panel_kur(self):
        p = self.sayfalar["panel"]
        for c in range(4):
            p.grid_columnconfigure(c, weight=1, uniform="k")
        p.grid_rowconfigure(1, weight=1)
        self.kart_degerleri = {}
        tanim = [("yat", "TOPLAM YAT", TEAL), ("musteri", "MÜŞTERİ", "#0E1624"),
                 ("rezervasyon", "REZERVASYON", GOLD), ("gelir", "ONAYLI GELİR", GREEN)]
        for i, (k, etiket, renk) in enumerate(tanim):
            kart = self.kart(p)
            kart.grid(row=0, column=i, sticky="nsew", padx=(0, 0 if i == 3 else 16))
            tk.Frame(kart, bg=renk, height=4).pack(fill="x")
            tk.Label(kart, text=etiket, bg=WHITE, fg=MUTED, font=("Segoe UI", 9, "bold"),
                     anchor="w").pack(fill="x", padx=20, pady=(16, 0))
            deger = tk.Label(kart, text="0", bg=WHITE, fg=NAVY, font=F_BIG, anchor="w")
            deger.pack(fill="x", padx=20)
            alt = tk.Label(kart, text="", bg=WHITE, fg=renk, font=F_SMALL, anchor="w")
            alt.pack(fill="x", padx=20, pady=(0, 16))
            self.kart_degerleri[k] = (deger, alt)

        sol = self.kart(p)
        sol.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=(0, 16), pady=(16, 0))
        tk.Label(sol, text="Yat Bazında Onaylı Gelir", bg=WHITE, fg=NAVY, font=F_H2,
                 anchor="w").pack(fill="x", padx=20, pady=(18, 4))
        self.grafik = tk.Canvas(sol, bg=WHITE, highlightthickness=0)
        self.grafik.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.grafik.bind("<Configure>", lambda e: self.grafik_ciz())

        sag = self.kart(p)
        sag.grid(row=1, column=2, columnspan=2, sticky="nsew", pady=(16, 0))
        tk.Label(sag, text="Yaklaşan Rezervasyonlar", bg=WHITE, fg=NAVY, font=F_H2,
                 anchor="w").pack(fill="x", padx=20, pady=(18, 10))
        self.yaklasan = self.tablo(sag, ("Tarih", "Müşteri", "Yat", "Durum"), (150, 120, 110, 90))

    def grafik_ciz(self):
        c = self.grafik
        c.delete("all")
        w = max(c.winfo_width(), 300)
        if not self.grafik_veri:
            c.create_text(w / 2, 80, text="Henüz veri yok", fill=MUTED, font=F_BODY)
            return
        maks = max(g for _, g in self.grafik_veri) or 1
        sol, sag = 130, 110
        alan = max(w - sol - sag, 60)
        renkler = [NAVY, GOLD, TEAL, MUTED, BLUE, ORANGE]
        for i, (ad, gelir) in enumerate(self.grafik_veri):
            y = 16 + i * 52
            c.create_text(0, y + 15, text=ad, anchor="w", fill=NAVY, font=F_BOLD)
            c.create_rectangle(sol, y + 4, sol + alan, y + 26, fill="#EFEAE0", outline="")
            uzunluk = alan * gelir / maks
            if uzunluk > 0:
                c.create_rectangle(sol, y + 4, sol + uzunluk, y + 26, fill=renkler[i % len(renkler)], outline="")
            c.create_text(sol + alan + 12, y + 15, text=tl(gelir), anchor="w", fill=MUTED, font=F_SMALL)

    def panel_yenile(self):
        s = self.db.istatistikler()
        d = self.kart_degerleri
        d["yat"][0].config(text=str(s["yat"]))
        d["yat"][1].config(text=f"{s['musait']} yat müsait")
        d["musteri"][0].config(text=str(s["musteri"]))
        d["musteri"][1].config(text="kayıtlı müşteri")
        d["rezervasyon"][0].config(text=str(s["rezervasyon"]))
        d["rezervasyon"][1].config(text=f"{s['onayli']} onaylı")
        d["gelir"][0].config(text=tl(s["gelir"]))
        d["gelir"][1].config(text="onaylı rezervasyonlardan")
        self.grafik_veri = [(r["ad"], r["gelir"]) for r in self.db.yat_gelirleri()]
        self.grafik_ciz()
        satirlar = []
        for i, r in enumerate(self.db.yaklasan_rezervasyonlar()):
            satirlar.append((str(i), (f"{r['baslangic']} → {r['bitis']}", r["musteri"], r["yat"], r["durum"]),
                             (DURUM_TAG.get(r["durum"], ""),)))
        self.satirlari_yaz(self.yaklasan, satirlar)

    # ---------- Yatlar ----------
    def yatlar_kur(self):
        p = self.sayfalar["yat"]
        p.grid_columnconfigure(0, minsize=320)
        p.grid_columnconfigure(1, weight=1)
        p.grid_rowconfigure(0, weight=1)
        form = self.kart(p)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.form_baslik(form, "Yat Bilgileri", "Listeden bir yat seçerek düzenleyin veya yeni yat ekleyin.")
        self.buton_blogu(form, self.yat_ekle, self.yat_guncelle, self.yat_sil, self.yat_form_temizle)
        self.y_ad = self.alan(form, "Yat Adı")
        self.y_model = self.alan(form, "Model")
        self.y_kapasite = self.alan(form, "Kapasite (kişi)")
        self.y_ucret = self.alan(form, "Günlük Ücret (₺)")
        self.y_liman = self.alan(form, "Liman")
        self.y_durum = self.secim(form, "Durum", ["Müsait", "Bakımda", "Kirada"])
        self.y_durum.set("Müsait")
        sag = tk.Frame(p, bg=BG)
        sag.grid(row=0, column=1, sticky="nsew")
        self.y_ara, self.y_say, _ = self.arama_cubugu(sag, self.yatlari_yukle)
        kart = self.kart(sag)
        kart.pack(fill="both", expand=True, pady=(12, 0))
        self.yat_tree = self.tablo(kart, ("ID", "Yat Adı", "Model", "Kapasite", "Günlük Ücret", "Liman", "Durum"),
                                   (50, 130, 190, 80, 110, 100, 90))
        self.yat_tree.bind("<<TreeviewSelect>>", self.yat_sec)

    def yatlari_yukle(self):
        satirlar_db = self.db.yatlari_listele()
        self.yat_map = {f"{y['ad']} · {y['liman']}": y["id"] for y in satirlar_db}
        filtre = self.y_ara.get().lower().strip()
        satirlar = []
        for y in satirlar_db:
            v = (y["id"], y["ad"], y["model"], y["kapasite"], tl(y["gunluk_ucret"]), y["liman"], y["durum"])
            if filtre and filtre not in " ".join(map(str, v)).lower():
                continue
            satirlar.append((str(y["id"]), v, (DURUM_TAG.get(y["durum"], ""),)))
        self.satirlari_yaz(self.yat_tree, satirlar)
        self.y_say.config(text=f"{len(satirlar)} kayıt")
        if hasattr(self, "r_yat"):
            self.r_yat["values"] = list(self.yat_map)

    def yat_sec(self, event=None):
        sec = self.yat_tree.selection()
        if not sec:
            return
        yat_id = int(sec[0])
        y = self.db.yat_getir(yat_id)
        if y:
            self.yat_form_temizle()
            self.secili_yat_id = yat_id
            self.y_ad.insert(0, y["ad"])
            self.y_model.insert(0, y["model"])
            self.y_kapasite.insert(0, str(y["kapasite"]))
            self.y_ucret.insert(0, str(int(y["gunluk_ucret"])))
            self.y_liman.insert(0, y["liman"])
            self.y_durum.set(y["durum"])

    def yat_form_temizle(self):
        self.secili_yat_id = None
        for e in (self.y_ad, self.y_model, self.y_kapasite, self.y_ucret, self.y_liman):
            e.delete(0, "end")
        self.y_durum.set("Müsait")

    def _yat_nesnesi(self):
        return Yat(self.y_ad.get(), self.y_model.get(), self.y_kapasite.get(),
                   self.y_ucret.get(), self.y_liman.get(), self.y_durum.get())

    def yat_ekle(self):
        try:
            self.db.yat_ekle(self._yat_nesnesi())
        except Exception as e:
            return self.hata_goster(e)
        self.yat_form_temizle()
        self.verileri_yenile()
        self.bildir("Yat kaydı eklendi.")

    def yat_guncelle(self):
        if not self.secili_yat_id:
            return messagebox.showwarning("Seçim gerekli", "Güncellemek için listeden bir yat seçin.")
        try:
            self.db.yat_guncelle(self.secili_yat_id, self._yat_nesnesi())
        except Exception as e:
            return self.hata_goster(e)
        self.yat_form_temizle()
        self.verileri_yenile()
        self.bildir("Yat kaydı güncellendi.")

    def yat_sil(self):
        if not self.secili_yat_id:
            return messagebox.showwarning("Seçim gerekli", "Silmek için listeden bir yat seçin.")
        if messagebox.askyesno("Silme onayı", "Seçili yat ve ona bağlı tüm rezervasyonlar silinecek. Devam edilsin mi?"):
            try:
                self.db.yat_sil(self.secili_yat_id)
            except Exception as e:
                return self.hata_goster(e)
            self.yat_form_temizle()
            self.verileri_yenile()
            self.bildir("Yat silindi.")

    # ---------- Müşteriler ----------
    def musteriler_kur(self):
        p = self.sayfalar["musteri"]
        p.grid_columnconfigure(0, minsize=320)
        p.grid_columnconfigure(1, weight=1)
        p.grid_rowconfigure(0, weight=1)
        form = self.kart(p)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.form_baslik(form, "Müşteri Bilgileri", "Listeden bir müşteri seçerek düzenleyin veya yeni müşteri ekleyin.")
        self.buton_blogu(form, self.musteri_ekle, self.musteri_guncelle, self.musteri_sil, self.musteri_form_temizle)
        self.m_ad = self.alan(form, "Ad Soyad")
        self.m_tel = self.alan(form, "Telefon")
        self.m_email = self.alan(form, "E-posta")
        self.m_tc = self.alan(form, "TC Kimlik No (opsiyonel)")
        sag = tk.Frame(p, bg=BG)
        sag.grid(row=0, column=1, sticky="nsew")
        self.m_ara, self.m_say, _ = self.arama_cubugu(sag, self.musterileri_yukle)
        kart = self.kart(sag)
        kart.pack(fill="both", expand=True, pady=(12, 0))
        self.musteri_tree = self.tablo(kart, ("ID", "Ad Soyad", "Telefon", "E-posta", "TC No"),
                                       (50, 180, 130, 220, 120))
        self.musteri_tree.bind("<<TreeviewSelect>>", self.musteri_sec)

    def musterileri_yukle(self):
        satirlar_db = self.db.musterileri_listele()
        self.musteri_map = {f"{m['ad_soyad']} · {m['email']}": m["id"] for m in satirlar_db}
        filtre = self.m_ara.get().lower().strip()
        satirlar = []
        for m in satirlar_db:
            v = (m["id"], m["ad_soyad"], m["telefon"], m["email"], m["tc_no"] or "-")
            if filtre and filtre not in " ".join(map(str, v)).lower():
                continue
            satirlar.append((str(m["id"]), v, ()))
        self.satirlari_yaz(self.musteri_tree, satirlar)
        self.m_say.config(text=f"{len(satirlar)} kayıt")
        if hasattr(self, "r_musteri"):
            self.r_musteri["values"] = list(self.musteri_map)

    def musteri_sec(self, event=None):
        sec = self.musteri_tree.selection()
        if not sec:
            return
        musteri_id = int(sec[0])
        m = self.db.musteri_getir(musteri_id)
        if m:
            self.musteri_form_temizle()
            self.secili_musteri_id = musteri_id
            self.m_ad.insert(0, m["ad_soyad"])
            self.m_tel.insert(0, m["telefon"])
            self.m_email.insert(0, m["email"])
            self.m_tc.insert(0, m["tc_no"] or "")

    def musteri_form_temizle(self):
        self.secili_musteri_id = None
        for e in (self.m_ad, self.m_tel, self.m_email, self.m_tc):
            e.delete(0, "end")

    def _musteri_nesnesi(self):
        return Musteri(self.m_ad.get(), self.m_tel.get(), self.m_email.get(), self.m_tc.get())

    def musteri_ekle(self):
        try:
            self.db.musteri_ekle(self._musteri_nesnesi())
        except Exception as e:
            return self.hata_goster(e)
        self.musteri_form_temizle()
        self.verileri_yenile()
        self.bildir("Müşteri kaydı eklendi.")

    def musteri_guncelle(self):
        if not self.secili_musteri_id:
            return messagebox.showwarning("Seçim gerekli", "Güncellemek için listeden bir müşteri seçin.")
        try:
            self.db.musteri_guncelle(self.secili_musteri_id, self._musteri_nesnesi())
        except Exception as e:
            return self.hata_goster(e)
        self.musteri_form_temizle()
        self.verileri_yenile()
        self.bildir("Müşteri kaydı güncellendi.")

    def musteri_sil(self):
        if not self.secili_musteri_id:
            return messagebox.showwarning("Seçim gerekli", "Silmek için listeden bir müşteri seçin.")
        if messagebox.askyesno("Silme onayı", "Seçili müşteri ve ona bağlı tüm rezervasyonlar silinecek. Devam edilsin mi?"):
            try:
                self.db.musteri_sil(self.secili_musteri_id)
            except Exception as e:
                return self.hata_goster(e)
            self.musteri_form_temizle()
            self.verileri_yenile()
            self.bildir("Müşteri silindi.")

    # ---------- Rezervasyonlar ----------
    def rezervasyonlar_kur(self):
        p = self.sayfalar["rez"]
        p.grid_columnconfigure(0, weight=1)
        p.grid_rowconfigure(1, weight=1)
        form = self.kart(p)
        form.grid(row=0, column=0, sticky="ew")
        ic = tk.Frame(form, bg=WHITE)
        ic.pack(fill="x", padx=20, pady=(16, 8))
        for c in range(5):
            ic.grid_columnconfigure(c, weight=1, uniform="rf")

        def yerlestir(etiket, widget, kolon):
            tk.Label(ic, text=etiket, bg=WHITE, fg=MUTED, font=F_SMALL, anchor="w").grid(
                row=0, column=kolon, sticky="w", padx=(0 if kolon == 0 else 8, 8), pady=(0, 4))
            widget.grid(row=1, column=kolon, sticky="ew", padx=(0 if kolon == 0 else 8, 8))

        self.r_musteri = ttk.Combobox(ic, state="readonly", font=F_BODY)
        self.r_yat = ttk.Combobox(ic, state="readonly", font=F_BODY)
        self.r_bas = TarihEntry(ic, degisti=lambda: self.fiyat_hesapla())
        self.r_bit = TarihEntry(ic, degisti=lambda: self.fiyat_hesapla())
        self.r_durum = ttk.Combobox(ic, values=["Onaylandı", "Beklemede", "İptal"], state="readonly", font=F_BODY)
        self.r_durum.set("Onaylandı")
        self.r_yat.bind("<<ComboboxSelected>>", lambda e: self.fiyat_hesapla())
        yerlestir("Müşteri", self.r_musteri, 0)
        yerlestir("Yat", self.r_yat, 1)
        yerlestir("Başlangıç tarihi", self.r_bas, 2)
        yerlestir("Bitiş tarihi", self.r_bit, 3)
        yerlestir("Durum", self.r_durum, 4)

        alt = tk.Frame(form, bg=WHITE)
        alt.pack(fill="x", padx=20, pady=(8, 16))
        ozet = tk.Frame(alt, bg="#F1ECE0", padx=16, pady=8)
        ozet.pack(side="left")
        tk.Label(ozet, text="TOPLAM TUTAR", bg="#F1ECE0", fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.r_toplam = tk.Label(ozet, text="₺0", bg="#F1ECE0", fg=TEAL, font=("Georgia", 20))
        self.r_toplam.pack(anchor="w")
        self.r_ozet = tk.Label(ozet, text="Yat ve tarih aralığı seçin", bg="#F1ECE0", fg=MUTED, font=F_SMALL)
        self.r_ozet.pack(anchor="w")
        btn = tk.Frame(alt, bg=WHITE)
        btn.pack(side="right")
        for metin, komut, bg, fg, hv in (
                ("Ekle", self.rez_ekle, TEAL, WHITE, TEAL_D),
                ("Güncelle", self.rez_guncelle, GOLD, NAVY, GOLD_D),
                ("Sil", self.rez_sil, RED_BG, RED, RED_BG_D),
                ("Temizle", self.rez_form_temizle, GHOST, NAVY, GHOST_D)):
            Dugme(btn, metin, komut, bg, fg, hv).pack(side="left", padx=4)

        alt_alan = tk.Frame(p, bg=BG)
        alt_alan.grid(row=1, column=0, sticky="nsew", pady=(16, 0))
        self.rz_ara, self.rz_say, cubuk = self.arama_cubugu(alt_alan, self.rezervasyonlari_yukle)
        self.rz_filtre = ttk.Combobox(cubuk, values=["Tümü", "Onaylandı", "Beklemede", "İptal"],
                                      state="readonly", width=12, font=F_BODY)
        self.rz_filtre.set("Tümü")
        self.rz_filtre.pack(side="left", padx=12)
        self.rz_filtre.bind("<<ComboboxSelected>>", lambda e: self.rezervasyonlari_yukle())
        kart = self.kart(alt_alan)
        kart.pack(fill="both", expand=True, pady=(12, 0))
        self.rez_tree = self.tablo(kart, ("ID", "Müşteri", "Yat", "Başlangıç", "Bitiş", "Gün", "Tutar", "Durum"),
                                   (50, 170, 150, 100, 100, 60, 110, 100))
        self.rez_tree.bind("<<TreeviewSelect>>", self.rez_sec)

    def rezervasyonlari_yukle(self):
        filtre = self.rz_ara.get().lower().strip()
        durum = self.rz_filtre.get()
        satirlar = []
        for r in self.db.rezervasyonlari_listele():
            try:
                gun = (datetime.strptime(r["bitis"], "%Y-%m-%d") - datetime.strptime(r["baslangic"], "%Y-%m-%d")).days
            except ValueError:
                gun = "-"
            v = (r["id"], r["musteri"], r["yat"], r["baslangic"], r["bitis"], gun, tl(r["toplam_tutar"]), r["durum"])
            if durum != "Tümü" and r["durum"] != durum:
                continue
            if filtre and filtre not in " ".join(map(str, v)).lower():
                continue
            satirlar.append((str(r["id"]), v, (DURUM_TAG.get(r["durum"], ""),)))
        self.satirlari_yaz(self.rez_tree, satirlar)
        self.rz_say.config(text=f"{len(satirlar)} kayıt")

    def fiyat_hesapla(self):
        try:
            y_id = self.yat_map.get(self.r_yat.get())
            if y_id is None:
                raise ValueError
            yat = self.db.yat_getir(y_id)
            rez = Rezervasyon(1, y_id, self.r_bas.get(), self.r_bit.get())
            gun = rez.gun_sayisi
            self.r_toplam.config(text=tl(rez.toplam_tutar(yat["gunluk_ucret"])))
            self.r_ozet.config(text=f"{gun} gün × {tl(yat['gunluk_ucret'])}")
        except Exception:
            self.r_toplam.config(text="₺0")
            self.r_ozet.config(text="Yat ve tarih aralığı seçin")

    def rez_sec(self, event=None):
        sec = self.rez_tree.selection()
        if not sec:
            return
        rez_id = int(sec[0])
        r = self.db.rezervasyon_getir(rez_id)
        if not r:
            return
        self.rez_form_temizle()
        self.secili_rez_id = rez_id
        m = self.db.musteri_getir(r["musteri_id"])
        y = self.db.yat_getir(r["yat_id"])
        if m:
            self.r_musteri.set(f"{m['ad_soyad']} · {m['email']}")
        if y:
            self.r_yat.set(f"{y['ad']} · {y['liman']}")
        self.r_bas.ayarla(r["baslangic"])
        self.r_bit.ayarla(r["bitis"])
        self.r_durum.set(r["durum"])

    def rez_form_temizle(self):
        self.secili_rez_id = None
        self.r_musteri.set("")
        self.r_yat.set("")
        self.r_bas.temizle()
        self.r_bit.temizle()
        self.r_durum.set("Onaylandı")
        self.fiyat_hesapla()

    def _rez_hazirla(self, haric_id=None):
        m_id = self.musteri_map.get(self.r_musteri.get())
        y_id = self.yat_map.get(self.r_yat.get())
        if m_id is None or y_id is None:
            raise ValueError("Müşteri ve yat seçimi zorunludur.")
        rez = Rezervasyon(m_id, y_id, self.r_bas.get(), self.r_bit.get(), self.r_durum.get())
        _ = rez.gun_sayisi
        yat = self.db.yat_getir(y_id)
        if rez.durum != "İptal":
            if yat["durum"] == "Bakımda":
                raise ValueError("Bu yat bakımda olduğu için rezerve edilemez.")
            if self.db.rezervasyon_cakismasi_var_mi(y_id, rez.baslangic.strftime("%Y-%m-%d"),
                                                    rez.bitis.strftime("%Y-%m-%d"), haric_id):
                raise ValueError("Bu yat seçilen tarihlerde zaten rezerve edilmiş.")
        return rez, yat

    def rez_ekle(self):
        try:
            rez, yat = self._rez_hazirla()
            self.db.rezervasyon_ekle(rez, yat["gunluk_ucret"])
        except Exception as e:
            return self.hata_goster(e)
        self.rez_form_temizle()
        self.verileri_yenile()
        self.bildir("Rezervasyon oluşturuldu.")

    def rez_guncelle(self):
        if not self.secili_rez_id:
            return messagebox.showwarning("Seçim gerekli", "Güncellemek için listeden bir rezervasyon seçin.")
        try:
            rez, yat = self._rez_hazirla(self.secili_rez_id)
            self.db.rezervasyon_guncelle(self.secili_rez_id, rez, yat["gunluk_ucret"])
        except Exception as e:
            return self.hata_goster(e)
        self.rez_form_temizle()
        self.verileri_yenile()
        self.bildir("Rezervasyon güncellendi.")

    def rez_sil(self):
        if not self.secili_rez_id:
            return messagebox.showwarning("Seçim gerekli", "Silmek için listeden bir rezervasyon seçin.")
        if messagebox.askyesno("Silme onayı", "Seçili rezervasyon silinsin mi?"):
            try:
                self.db.rezervasyon_sil(self.secili_rez_id)
            except Exception as e:
                return self.hata_goster(e)
            self.rez_form_temizle()
            self.verileri_yenile()
            self.bildir("Rezervasyon silindi.")
