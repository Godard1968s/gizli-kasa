# Gizli Kasa

Dosya ve klasörlerinizi parolayla şifreleyen, internete bağlanmayan, sade bir Windows (Python/tkinter) uygulaması.

**Yapımcı:** Bedirhan · **Sürüm:** 1.3

## Özellikler

- **Dosya veya klasör şifreleme:** Klasörler içindekilerle birlikte tek bir `.gkasa` dosyası olur.
- **Yerinde şifreleme:** Şifrelenen öğenin düz hali gider, yerine şifreli hali kalır. Düz hali, şifreli dosya diskten geri çözülüp doğrulandıktan sonra kaldırılır.
- **Güçlü şifreleme:** AES-256-GCM (gizlilik + değiştirilmediğinin doğrulanması), anahtar parolanızdan scrypt ile türetilir.
- **Kendini imha:** Parola 3 kez yanlış girilirse şifreli dosya silinir.
- **Çevrimdışı:** Hiçbir veri internete gönderilmez, parola diske yazılmaz.
- **Uygulama içi kılavuz:** Yardım menüsü veya `F1`.

## İndirme (Windows, hazır `.exe`)

Python kurmadan kullanmak için:

1. [Releases sayfasından](https://github.com/Godard1968s/gizli-kasa/releases/latest) `GizliKasa_v1.3_Windows.zip` dosyasını indirin.
2. Zip'i açın ve `GizliKasa.exe` dosyasına çift tıklayın.

Uygulama imzalı olmadığı için Windows ilk açılışta "tanınmayan uygulama" uyarısı verebilir. **Daha fazla bilgi → Yine de çalıştır** deyin. Güvenmek istemezseniz kaynak kodu inceleyip kendiniz de çalıştırabilirsiniz (aşağıya bakın).

## Kaynak koddan kurulum (Python ile)

Gereksinimler: Python 3.10+ (tkinter dahil, Windows kurulumunda varsayılan gelir).

```
pip install cryptography
```

## Çalıştırma

```
python gizli_kasa.pyw
```

veya Windows'ta `gizli_kasa.pyw` dosyasına çift tıklayın (`.pyw` siyah konsol penceresi açmaz).

## Kullanım

**Şifrelemek için:**
1. **Dosya...** veya **Klasör...** ile öğeyi seçin.
2. En az 8 karakterlik bir parola girin.
3. **Şifrele**'ye basıp uyarıyı onaylayın. Öğenin yerinde `.gkasa` dosyası kalır.

**Çözmek için:**
1. **Dosya...** ile `.gkasa` dosyasını seçin.
2. Parolayı girip **Çöz**'e basın. Asıl öğe orijinal adıyla geri gelir.

Aynı adda bir öğe varsa üzerine yazılmaz, ada `_1` eklenir.

## Üç yanlış kuralı

Çözerken parola 3 kez yanlış girilirse şifreli dosya **kalıcı olarak silinir**. Her yanlış denemede kalan hak gösterilir. Bu kural v1.2 ve sonrasıyla şifrelenen dosyalar için geçerlidir.

> **Önemli:** Bu, gerçek bir saldırıya karşı koruma değildir. Sayaç dosyanın içinde tutulur ve yalnızca bu uygulama üzerinden çalışır. Dosyayı kopyalayıp başka bir araçla deneyen biri sayaca takılmaz. Asıl koruma parolanızın gücüdür (en az 12 karakter önerilir).

## Güvenlik ayrıntıları

| Konu | Ayrıntı |
|---|---|
| Şifreleme | AES-256-GCM |
| Anahtar türetme | scrypt (N=2^15, r=8, p=1), dosya başına rastgele 16 bayt salt |
| Nonce | Her şifrelemede rastgele 12 bayt |
| Bütünlük | GCM kimlik doğrulama etiketi; değişen/bozulan dosya reddedilir |
| Dosya biçimi | `GKASA3` + sayaç (1 bayt) + salt + nonce + şifreli veri |
| Silme | Düz dosyanın üzerine sıfır yazılıp silinir |

## Sınırlamalar

- Parola kurtarma yoktur. **Parolayı unutursanız veri kurtarılamaz.**
- Dosya ve klasörler bellekte işlenir; çok büyük (birkaç GB) veriler yavaşlayabilir.
- SSD'lerde ve bulut klasörlerinde (OneDrive vb.) eski kopyaların kalmayacağı garanti edilemez.
- Bağımsız bir güvenlik denetiminden geçmemiştir; hayati önemdeki veriler için kendi risk değerlendirmenizi yapın.

## Sürüm notları

- **1.3:** Uygulama içi kılavuz ve Hakkında penceresi, Türkçe karakterli arayüz.
- **1.2:** Yerinde şifreleme, 3 yanlış parolada imha.
- **1.1:** Klasör şifreleme.
- **1.0:** İlk sürüm (dosya şifreleme).

Eski sürümlerle şifrelenmiş dosyalar yeni sürümle de çözülür.

## Sorumluluk reddi

Bu program "olduğu gibi" sunulur. Veri kaybı, unutulan parola veya yanlış kullanımdan doğan zararlardan yapımcı sorumlu değildir. Önemli verilerinizi yedeklemek sizin sorumluluğunuzdadır.

## Kullanılan bileşenler ve lisansları

| Bileşen | Lisans | Not |
|---|---|---|
| [Python](https://docs.python.org/3/license.html) (tkinter dahil) | PSF License v2 | Hazır `.exe` içinde Python de paketlidir. |
| [cryptography](https://github.com/pyca/cryptography) | Apache-2.0 **veya** BSD-3-Clause | İkisinden biri seçilebilir. |
| [PyInstaller](https://pyinstaller.org/en/stable/license.html) | GPL-2.0 + önyükleyici istisnası | Yalnızca `.exe` derlemek için kullanılır. Üretilen `.exe` istenen lisansla dağıtılabilir. |

Hazır `.exe` dağıtımına Python ve cryptography lisans bildirimleri eşlik eder, ayrıntılar [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) dosyasındadır.

"Python", Python Software Foundation'ın tescilli ticari markasıdır. Bu proje Python Software Foundation ile bağlantılı değildir.

## Lisans

[MIT Lisansı](LICENSE) · © 2026 Bedirhan
