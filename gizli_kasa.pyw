"""
Gizli Kasa - basit, gizlilik odaklı dosya ve klasör şifreleme uygulaması.

Yapımcı: Bedirhan
Sürüm: 1.3

- Şifreleme: AES-256-GCM (hem gizlilik hem bütünlük/doğrulama sağlar)
- Anahtar: Parolanızdan scrypt ile türetilir (rastgele "salt" ile)
- Her şifreleme için yeni rastgele salt ve nonce kullanılır
- Hiçbir şey internete gönderilmez, parola diske yazılmaz
- Dosya VEYA klasör doğrudan (yerinde) şifrelenir
- Parola 3 kez yanlış girilirse ŞİFRELİ dosya silinir (kendini imha)

Kurulum:  pip install cryptography
Çalıştır: gizli_kasa.pyw dosyasına çift tıkla
"""

import io
import os
import zipfile

import tkinter as tk
from tkinter import filedialog, messagebox

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

YAPIMCI = "Bedirhan"   # buraya kendi adınızı yazabilirsiniz
SURUM = "1.3"

MAGIC_V1 = b"GKASA1"   # eski biçim (yalnızca dosya)
MAGIC_V2 = b"GKASA2"   # dosya + klasör, orijinal ad saklanır
MAGIC_V3 = b"GKASA3"   # V2 + yanlış deneme sayacı (3 hatada imha)
SALT_LEN = 16
NONCE_LEN = 12
UZANTI = ".gkasa"
MAX_HATA = 3

KILAVUZ = f"""GİZLİ KASA - KULLANIM KILAVUZU  (v{SURUM})

NEDİR?
Gizli Kasa, dosyalarınızı ve klasörlerinizi bir parola ile şifreleyen küçük bir
programdır. Şifrelenen veri, parolayı bilmeyen kimse tarafından okunamaz.
Program internete bağlanmaz, parolanızı hiçbir yere kaydetmez.

HIZLI BAŞLANGIÇ
Şifrelemek için:
  1. "Dosya..." veya "Klasör..." düğmesiyle şifrelenecek öğeyi seçin.
  2. Parola kutusuna en az 8 karakterlik bir parola yazın.
  3. "Şifrele"ye basın ve çıkan uyarıyı okuyup onaylayın.
  Sonuç: Öğenin düz hali gider, yerine aynı konumda ".gkasa" uzantılı şifreli
  dosya kalır. (Klasörler içindekilerle birlikte tek bir .gkasa dosyası olur.)

Çözmek için:
  1. "Dosya..." ile .gkasa dosyasını seçin.
  2. Şifrelerken kullandığınız parolayı girin.
  3. "Çöz"e basın.
  Sonuç: Asıl dosya/klasör orijinal adıyla geri gelir, .gkasa dosyası kalkar.
  Aynı adda bir öğe zaten varsa üzerine yazılmaz, ada _1 eklenir.

ÜÇ YANLIŞ KURALI (KENDİNİ İMHA)
Çözerken parola 3 kez yanlış girilirse şifreli dosya KALICI OLARAK SİLİNİR.
Her yanlış denemede kalan hakkınız gösterilir. Doğru parola girildiğinde veri
zaten çözülür. Bu kural yalnızca v1.2 ve sonrası sürümlerle şifrelenmiş
dosyalar için geçerlidir.
  * Yazım hatası yapmamak için parolayı bir parola yöneticisinden yapıştırın.
  * Çok önemli verilerin kopyasını başka bir yerde saklamanız önerilir.

İYİ BİR PAROLA
  * En az 12 karakter, mümkünse 16 ve üzeri.
  * Birkaç rastgele kelimeden oluşan bir parola cümlesi iyi bir seçimdir.
  * Başka yerlerde kullandığınız parolaları kullanmayın.
  * PAROLAYI UNUTURSANIZ VERİYİ KURTARMANIN HİÇBİR YOLU YOKTUR.

GÜVENLİK AYRINTILARI
  * Şifreleme: AES-256-GCM. Hem gizlilik hem de değiştirilmediğinin kontrolü.
  * Anahtar türetme: scrypt (N=32768, r=8, p=1), her dosya için rastgele salt.
  * Her şifrelemede yeni rastgele nonce kullanılır.
  * Şifreli dosya bozulur veya değiştirilirse çözme reddedilir.
  * Şifrelemeden sonra düz dosyanın üzerine sıfır yazılıp silinir. Ancak
    SSD'lerde ve bulut klasörlerinde (OneDrive vb.) eski kopyaların
    kalmayacağı garanti edilemez.

SINIRLAMALAR - LÜTFEN OKUYUN
  * İmha sayacı gerçek bir saldırıya karşı koruma DEĞİLDİR. Sayaç dosyanın
    içinde tutulur ve yalnızca bu program üzerinden çalışır. Dosyanın kopyasını
    alıp başka bir araçla deneyen biri sayaca takılmaz. Asıl koruma
    parolanızın gücüdür.
  * Dosya ve klasörler bellekte işlenir. Çok büyük (birkaç GB) veriler
    yavaşlayabilir veya bellek yetmeyebilir.
  * Program bağımsız bir güvenlik uzmanı tarafından denetlenmemiştir. Hayati
    önemde veriler için kendi risk değerlendirmenizi yapın.

SIK SORULAN SORULAR
  Parolamı unuttum, ne yapabilirim?
    Maalesef hiçbir şey. Parola kurtarma yoktur.
  .gkasa dosyasının adını değiştirsem olur mu?
    Evet. Orijinal ad dosyanın içinde saklanır.
  Dosyayı başka bir bilgisayara götürüp açabilir miyim?
    Evet. O bilgisayarda Gizli Kasa ve doğru parola yeterlidir.
  Eski sürümle şifrelediğim dosyalar açılır mı?
    Evet, v1.0 ve sonrasıyla şifrelenenler açılır.

SORUMLULUK REDDİ
Bu program "olduğu gibi" sunulur. Veri kaybı, unutulan parola veya yanlış
kullanımdan doğan zararlardan yapımcı sorumlu tutulamaz. Önemli verilerinizi
yedeklemek sizin sorumluluğunuzdadır.
"""

HAKKINDA = f"""Gizli Kasa v{SURUM}

Yapımcı: {YAPIMCI}

AES-256-GCM ve scrypt ile çalışan, internete bağlanmayan
dosya ve klasör şifreleme aracı.

Kullanım için: Yardım > Kullanım kılavuzu"""


class ImhaEdildi(Exception):
    """Parola 3 kez yanlış girildi, şifreli dosya silindi."""


class YanlisParola(Exception):
    def __init__(self, kalan):
        super().__init__(f"Parola yanlış. Kalan hak: {kalan}")
        self.kalan = kalan


# ---------------------------------------------------------------- şifreleme
def anahtar_uret(parola: str, salt: bytes) -> bytes:
    kdf = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1)
    return kdf.derive(parola.encode("utf-8"))


def sifrele_bytes(veri: bytes, parola: str) -> bytes:
    """V3 paketi: MAGIC + sayaç(1 bayt) + salt + nonce + şifreli veri."""
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    anahtar = anahtar_uret(parola, salt)
    sifreli = AESGCM(anahtar).encrypt(nonce, veri, MAGIC_V3)
    return MAGIC_V3 + bytes([0]) + salt + nonce + sifreli


def coz_bytes(paket: bytes, parola: str):
    """(magic, açık_veri) döndürür. Parola yanlışsa InvalidTag fırlatır."""
    magic = paket[:6]
    if magic not in (MAGIC_V1, MAGIC_V2, MAGIC_V3):
        raise ValueError("Bu dosya Gizli Kasa ile şifrelenmemiş.")
    ofset = 7 if magic == MAGIC_V3 else 6
    govde = paket[ofset:]
    salt = govde[:SALT_LEN]
    nonce = govde[SALT_LEN:SALT_LEN + NONCE_LEN]
    sifreli = govde[SALT_LEN + NONCE_LEN:]
    anahtar = anahtar_uret(parola, salt)
    return magic, AESGCM(anahtar).decrypt(nonce, sifreli, magic)


# ------------------------------------------------------------ yardımcılar
def bos_yol(yol: str) -> str:
    """Var olan bir dosyanın üstüne yazmamak için yeni ad üretir."""
    if not os.path.exists(yol):
        return yol
    taban, uzanti = os.path.splitext(yol)
    i = 1
    while os.path.exists(f"{taban}_{i}{uzanti}"):
        i += 1
    return f"{taban}_{i}{uzanti}"


def klasor_zip_bytes(klasor: str) -> bytes:
    buf = io.BytesIO()
    kok = os.path.abspath(klasor)
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for dizin, alt_klasorler, dosyalar in os.walk(kok):
            goreli_dizin = os.path.relpath(dizin, kok)
            if not dosyalar and not alt_klasorler and goreli_dizin != ".":
                z.writestr(goreli_dizin.replace(os.sep, "/") + "/", "")
            for ad in dosyalar:
                tam = os.path.join(dizin, ad)
                z.write(tam, os.path.relpath(tam, kok))
    return buf.getvalue()


def guvenli_zip_ac(veri: bytes, hedef: str):
    os.makedirs(hedef, exist_ok=True)
    hedef_tam = os.path.realpath(hedef)
    with zipfile.ZipFile(io.BytesIO(veri)) as z:
        for uye in z.infolist():
            yol = os.path.realpath(os.path.join(hedef_tam, uye.filename))
            if not (yol == hedef_tam or yol.startswith(hedef_tam + os.sep)):
                raise ValueError("Arşivde güvensiz yol bulundu.")
        z.extractall(hedef_tam)


def kalici_sil(yol: str):
    """Dosyanın üzerine sıfır yazıp siler; klasörse içindekilerle birlikte."""
    def dosya_sil(f):
        try:
            boyut = os.path.getsize(f)
            with open(f, "r+b") as fh:
                kalan = boyut
                while kalan > 0:
                    parca = min(kalan, 1024 * 1024)
                    fh.write(b"\x00" * parca)
                    kalan -= parca
                fh.flush()
                os.fsync(fh.fileno())
        except OSError:
            pass
        os.remove(f)

    if os.path.isdir(yol):
        for dizin, alt, dosyalar in os.walk(yol, topdown=False):
            for ad in dosyalar:
                dosya_sil(os.path.join(dizin, ad))
            for ad in alt:
                os.rmdir(os.path.join(dizin, ad))
        os.rmdir(yol)
    else:
        dosya_sil(yol)


def sayac_oku(yol: str) -> int:
    with open(yol, "rb") as f:
        f.seek(6)
        return f.read(1)[0]


def sayac_yaz(yol: str, deger: int):
    with open(yol, "r+b") as f:
        f.seek(6)
        f.write(bytes([deger]))
        f.flush()
        os.fsync(f.fileno())


# ------------------------------------------------------------- ana işlemler
def sifrele_yol(yol: str, parola: str) -> str:
    """Dosya/klasörü şifreler; doğrulama başarılıysa düz halini kaldırır."""
    yol = os.path.abspath(yol)
    ad = os.path.basename(yol.rstrip("\\/"))
    if os.path.isdir(yol):
        tur, icerik = b"D", klasor_zip_bytes(yol)
    else:
        tur = b"F"
        with open(yol, "rb") as f:
            icerik = f.read()
    ad_bytes = ad.encode("utf-8")
    yuk = tur + len(ad_bytes).to_bytes(2, "big") + ad_bytes + icerik

    cikti = bos_yol(yol + UZANTI)
    with open(cikti, "wb") as f:
        f.write(sifrele_bytes(yuk, parola))

    # düz halini kaldırmadan önce diskteki şifreli dosyayı geri çözüp doğrula
    with open(cikti, "rb") as f:
        _, geri = coz_bytes(f.read(), parola)
    if geri != yuk:
        os.remove(cikti)
        raise RuntimeError("Doğrulama başarısız, hiçbir şey değiştirilmedi.")
    kalici_sil(yol)
    return cikti


def coz_yol(yol: str, parola: str) -> str:
    """Şifreli dosyayı çözer; başarılıysa .gkasa dosyası yerini asıl dosyaya bırakır."""
    yol = os.path.abspath(yol)
    with open(yol, "rb") as f:
        paket = f.read()
    magic = paket[:6]
    if magic not in (MAGIC_V1, MAGIC_V2, MAGIC_V3):
        raise ValueError("Bu dosya Gizli Kasa ile şifrelenmemiş.")

    try:
        magic, veri = coz_bytes(paket, parola)
    except InvalidTag:
        if magic == MAGIC_V3:
            hata = sayac_oku(yol) + 1
            if hata >= MAX_HATA:
                kalici_sil(yol)
                raise ImhaEdildi(
                    f"Parola {MAX_HATA} kez yanlış girildi. Şifreli dosya silindi."
                )
            sayac_yaz(yol, hata)
            raise YanlisParola(MAX_HATA - hata)
        raise ValueError("Parola yanlış veya dosya bozulmuş.")

    klasor = os.path.dirname(yol)
    if magic == MAGIC_V1:
        ad = os.path.basename(yol)
        ad = ad[:-len(UZANTI)] if ad.endswith(UZANTI) else ad + ".cozulmus"
        cikti = bos_yol(os.path.join(klasor, ad))
        with open(cikti, "wb") as f:
            f.write(veri)
    else:
        tur = veri[:1]
        n = int.from_bytes(veri[1:3], "big")
        ad = os.path.basename(veri[3:3 + n].decode("utf-8")) or "cozulmus"
        icerik = veri[3 + n:]
        cikti = bos_yol(os.path.join(klasor, ad))
        if tur == b"D":
            guvenli_zip_ac(icerik, cikti)
        else:
            with open(cikti, "wb") as f:
                f.write(icerik)

    os.remove(yol)     # şifreli dosya yerini asıl dosyaya bıraktı
    return cikti


# --------------------------------------------------------------------- arayüz
class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gizli Kasa")
        self.geometry("480x310")
        self.resizable(False, False)
        try:    # simge dosyası yanında yoksa sessizce varsayılan simge kullanılır
            klasor = os.path.dirname(os.path.abspath(__file__))
            self.iconbitmap(os.path.join(klasor, "gizli_kasa.ico"))
        except Exception:
            pass

        self.yol = tk.StringVar()
        self.parola = tk.StringVar()

        menu = tk.Menu(self)
        yardim = tk.Menu(menu, tearoff=0)
        yardim.add_command(label="Kullanım kılavuzu   (F1)", command=self.kilavuz_ac)
        yardim.add_command(label="Hakkında", command=self.hakkinda_ac)
        menu.add_cascade(label="Yardım", menu=yardim)
        self.config(menu=menu)
        self.bind("<F1>", lambda e: self.kilavuz_ac())

        tk.Label(self, text="Dosya veya klasör:").pack(anchor="w", padx=16, pady=(14, 0))
        satir = tk.Frame(self)
        satir.pack(fill="x", padx=16)
        tk.Entry(satir, textvariable=self.yol).pack(side="left", fill="x", expand=True)
        tk.Button(satir, text="Dosya...", command=self.dosya_sec).pack(side="left", padx=(6, 0))
        tk.Button(satir, text="Klasör...", command=self.klasor_sec).pack(side="left", padx=(4, 0))

        tk.Label(self, text="Parola:").pack(anchor="w", padx=16, pady=(12, 0))
        tk.Entry(self, textvariable=self.parola, show="*").pack(fill="x", padx=16)

        butonlar = tk.Frame(self)
        butonlar.pack(pady=16)
        tk.Button(butonlar, text="Şifrele", width=14, command=self.sifrele).pack(side="left", padx=8)
        tk.Button(butonlar, text="Çöz", width=14, command=self.coz).pack(side="left", padx=8)

        tk.Label(
            self,
            text=f"Parola {MAX_HATA} kez yanlış girilirse şifreli dosya silinir.\n"
                 "Parolayı unutursanız dosya kurtarılamaz.",
            fg="gray",
        ).pack()

        tk.Label(
            self,
            text=f"Gizli Kasa v{SURUM} - Yapımcı: {YAPIMCI}",
            fg="gray",
            font=("Segoe UI", 8),
        ).pack(side="bottom", pady=6)

    # --- yardım pencereleri
    def kilavuz_ac(self):
        if getattr(self, "_kilavuz", None) is not None:
            try:
                self._kilavuz.lift()
                self._kilavuz.focus_force()
                return
            except tk.TclError:
                self._kilavuz = None
        pen = tk.Toplevel(self)
        pen.title("Gizli Kasa - Kullanım kılavuzu")
        pen.geometry("640x560")
        self._kilavuz = pen

        cerceve = tk.Frame(pen)
        cerceve.pack(fill="both", expand=True, padx=8, pady=8)
        kaydirma = tk.Scrollbar(cerceve)
        kaydirma.pack(side="right", fill="y")
        metin = tk.Text(
            cerceve, wrap="word", yscrollcommand=kaydirma.set,
            font=("Segoe UI", 10), padx=10, pady=8, spacing3=2,
        )
        metin.pack(side="left", fill="both", expand=True)
        kaydirma.config(command=metin.yview)
        metin.insert("1.0", KILAVUZ)
        metin.config(state="disabled")

        tk.Button(pen, text="Kapat", width=12, command=pen.destroy).pack(pady=(0, 8))

    def hakkinda_ac(self):
        messagebox.showinfo("Hakkında", HAKKINDA)

    # --- seçiciler
    def dosya_sec(self):
        yol = filedialog.askopenfilename()
        if yol:
            self.yol.set(yol)

    def klasor_sec(self):
        yol = filedialog.askdirectory()
        if yol:
            self.yol.set(yol)

    def _kontrol(self):
        yol = self.yol.get().strip().strip('"')
        parola = self.parola.get()
        if not yol or not os.path.exists(yol):
            messagebox.showerror("Hata", "Geçerli bir dosya veya klasör seçin.")
            return None
        if len(parola) < 8:
            messagebox.showerror("Hata", "Parola en az 8 karakter olmalı.")
            return None
        return yol, parola

    def sifrele(self):
        sonuc = self._kontrol()
        if not sonuc:
            return
        if not messagebox.askokcancel(
            "Onay",
            "Dosya/klasör şifrelenecek, düz hali yerine şifreli hali kalacak.\n\n"
            f"Parola {MAX_HATA} kez yanlış girilirse şifreli dosya SİLİNİR.\n"
            "Parolayı unutursanız veri kurtarılamaz.\n\nDevam edilsin mi?",
        ):
            return
        try:
            self.config(cursor="watch")
            self.update_idletasks()
            cikti = sifrele_yol(*sonuc)
            messagebox.showinfo("Tamam", f"Şifrelendi:\n{cikti}")
            self.parola.set("")
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            self.config(cursor="")

    def coz(self):
        sonuc = self._kontrol()
        if not sonuc:
            return
        try:
            self.config(cursor="watch")
            self.update_idletasks()
            cikti = coz_yol(*sonuc)
            messagebox.showinfo("Tamam", f"Çözüldü:\n{cikti}")
            self.parola.set("")
        except ImhaEdildi as e:
            messagebox.showerror("Dosya silindi", str(e))
            self.yol.set("")
        except YanlisParola as e:
            messagebox.showwarning("Yanlış parola", str(e))
        except Exception as e:
            messagebox.showerror("Hata", str(e))
        finally:
            self.config(cursor="")


if __name__ == "__main__":
    Uygulama().mainloop()
