# Bahrirota · O1 üzerinde sıcaklık tahmini ve erken uyarı

Bahrirota, T3 Gemstone O1’in kart üstü sensörünü saniyede bir okur. **30 saniye sonraki sıcaklığı tahmin eder** ve hızlı bir yükseliş beklediğinde operatörü uyarır. Hedef anı geldiğinde tahmini gerçek ölçümle karşılaştırır. Tüm hesaplar kartta, çevrimdışı çalışır.

[Jüri testi](#kurulum-ve-çalıştırma) · [Sonuçlar](#sonuçlar) · [Demo videosu](#demo-videosu) · [Yöntem](docs/yontem.md) · [İkinci kart](docs/kart-b/README.md)

![600 saniyelik ana testte gerçek sıcaklık ile V4 tahmini. Dört artış sırasıyla 29, 22, 22 ve 24 saniye önce işaretlendi. Son uyarının süresi dolmadı.](docs/ana-test.svg)

Ana testte ilk uyarı **01:29** anında geldi. Sensörde hızlı artış ölçütü **01:58** anında karşılandı. Grafikteki yeşil çizgi her saniye için 30 saniye önce yapılmış tahmini gösterir. Turuncu alanlar uyarı ile artış arasındaki süreyi gösterir. [Grafiği üreten kod](training/ana_grafik.py)

## Problem ve kullanım senaryosu

Bir elektronik kutusunu izleyen operatör, sıcaklık yükselirken hangi anda sistem yükünü ve sensör eğilimini incelemeli? Bahrirota tekrarlayan ısınma hareketlerini öğrenir. Yerel çıkarım, veriyi bir sunucuya aktarma ihtiyacını ortadan kaldırır. Ölçüm ve karar aynı kartta gerçekleşir.

- **Ön uyarı** önümüzdeki 30 saniyede bir artış beklendiğini bildirir.
- **Hızlı artış** son beş sıcaklık ölçümünün medyanı, 10 saniye önceki beşlinin medyanını en az 0,08 °C aştığında kaydedilir. İki olay arasında 30 saniyeden fazla süre gerekir.
- **Tahmin uyumsuzluğu** son beş tamamlanmış tahminden en az dördünde hata 0,16 °C’ye ulaştığında görüntülenir.

Bu eşikler laboratuvarda gözlenen hareketleri tarif eder. Prototipin fiziksel arıza, tehlike veya sahadaki aşırı ısınmayı belirleme yeteneği sınanmadı.

## Donanım düzeneği

| Bileşen | Görevi |
|---|---|
| T3 Gemstone O1 | Sensör okuma, çıkarım, uyarı, yerel kayıt ve terminal görünümü |
| Kart üstü HDC2010 | Linux IIO üzerinden 1 Hz sıcaklık (°C) ve bağıl nem (%RH) |
| CPU ve isteğe bağlı C7x | Varsayılan ONNX CPU, alternatif CNN yürütücüsü TIDL 16 bit |
| Linux sistem sayaçları | Operatör için işlemci yükü, bellek ve termal bölge sıcaklığı |

Model yalnızca sıcaklık ve bağıl nem kullanır. Sistem sayaçları tahmine girmez. [Veri akışı ve kaynak dosyaları](src/README.md)

## Kurulum ve çalıştırma

Aşağıdaki komutlar yarışma deposunun kökünden çalışır. Referans ortam T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04), Python 3.10, Bash ve t3-gem-o1-edgeai 11.0’dır. O1’de paketle gelen NumPy ve TI ONNX Runtime 1.15.0 kullanılır. Kartta PyPI üzerinden ONNX Runtime kurmak TI sağlayıcısını gölgeleyebilir. [Python](requirements.txt) ve [sistem](apt.txt) bağımlılıkları için ek kurulum gerekmez. Modeller ve test verisi depodadır.

### Jüri değerlendirmesi

[Resmî ölçüm aracı](../../olcum/README.md) referans kartta ortamı hazırlar ve takımın [değerlendirme betiğini](degerlendir.sh) ağ erişimi kapalıyken çalıştırır. Varsayılan sürüm **V4 · ONNX CPU**.

```bash
python3 olcum/kontrol.py --takim bahrirota
sudo python3 olcum/calistir.py --takim bahrirota
```

Beklenen sonuç `basarili` durumunda, `Sicaklik_MAE_30s_C` metriğinde 561 hedef için yaklaşık **0,03915 °C**. Araç çalıştırma günlüklerini `sonuclar/` altında saklar.

### Kartta canlı çalışma

```bash
source /opt/t3-edgeai-env
python3 -B takimlar/bahrirota/src/izle.py --adet 240 --kayit oturum01.csv
```

Kayıt isteğe bağlıdır. Var olan dosyanın üzerine yazılmaz. Tek bir HDC2010 bulunamazsa uygulama durur. İlk tahmin 9. saniyede, ilk 30 saniyelik hata 39. saniyede çıkar. Terminal için en az 80 sütun ve 24 satır önerilir.

Alternatif TIDL 16 bit çalıştırması O1’de root yetkisi gerektirir. Her CNN çağrısında C7x işlem sayacı doğrulanır. Doğrulama başarısızsa işlem durur.

```bash
sudo bash -c 'source /opt/t3-edgeai-env && python3 -B takimlar/bahrirota/src/izle.py --motor tidl16 --adet 80'
```

### Bilgisayarda tekrarlama

Python 3.11 ile temiz bir sanal ortamda çalıştırın. İlk kurulumdan sonra değerlendirme çevrimdışıdır. Bu işlem kartın donanım gecikmesini ölçmez.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy==1.26.4 onnxruntime==1.21.0
bash takimlar/bahrirota/degerlendir.sh
python3 -B -m unittest discover -s takimlar/bahrirota/training
```

Doğrudan çalıştırılan betik `takimlar/bahrirota/sonuc.json` dosyasını üretir. Jüri aracı çalıştırdığında girdiyi `TEST_SETI`, çıktıyı `CIKTI_DIZINI` belirler. [Tekrar oynatma ve ek kontroller](docs/tekrar.md)

## Model

**Birincil ölçüt** 30 saniye sonraki sıcaklık tahmininin ortalama mutlak hatasıdır (MAE). Her tahmin için 30 saniye sonraki gerçek sıcaklıkla arasındaki farkın mutlak değerini alıp ortalamasını hesaplıyoruz. Operatör bu hatayı doğrudan °C cinsinden okuyabilir. Küçük değer daha iyidir. İlk 10 ölçüm geçmişi oluşturur. Son 30 tahminin hedefi kaydın dışında kaldığından 600 ölçümden 561 hedef elde edilir.

**Tahmin ve karar.** Ridge, LSTM ve 1D-CNN kısa geçmişten temel tahminler üretir. V3 öğrenilen 122 saniyelik çevrimi kullanır. V4, son 30 saniyenin sıcaklık şeklini eğitim verisindeki benzer pencerelerle karşılaştırır. Bir artış gözlendiyse o artıştan beri geçen süreyi de hesaba katar. En yakın komşuların ağırlıklı sıcaklık değişimi +30 saniye tahminini düzeltir. Artış oyları ayrı bir uyarı kararı üretir. Benzerlik azaldıkça komşuların etkisi düşer. [Karar eşikleri ve özellikler](docs/yontem.md)

**Eğitim ve test ayrımı.** Kendi HDC2010 kayıtlarımızı kullandık. İlk Ridge eğitimi O1’de, sonraki eğitimler macOS’ta yapıldı. Eğitim süresini ayrıca ölçmedik. V4 için üç oturumdan 523 etiketli pencere ürettik. Pencereler arasında örtüşme var. Her oturumda geçmiş sıfırlanır. [Eğitim adımları](training/README.md) · [Model dosyaları](model/)

| Kart ve tarih | Ölçüm sayısı | Kullanım |
|---|---:|---|
| A · 14 Aralık 2026 | 160 + 120 + 420 | Eğitim, model seçimi ve çevrim öğrenimi |
| A | 80 + 450 + 180 | İlk sürüm arşivi ve geliştirme kontrolleri |
| A | 600 | [V4 ana test seti](test-seti/README.md) |
| A | 300 | [Ayrı canlı kontrol](docs/canli300/README.md) |
| B · 15 Aralık 2026 | 10.000 | [Sabit V4 ile ikinci kart deneyi](docs/kart-b/README.md) |

Toplam 12.310 gerçek ölçüm çifti var. Ana test kaydı alınırken V3 çalışıyordu. İlk satır ve kayıt durumu kontrol edildikten sonra, veri dizisi aktarılmadan önce V4 için [yerel dosya özetleri](docs/v4-kilit.sha256) alındı. Bu 600 örnek V4 eğitiminde kullanılmadı.

## Sonuçlar

### Jüri test seti · Kart A

| CNN yürütücüsü | +30 sn MAE | Ortalama güncelleme | P95 | Ölçüm hızı |
|---|---:|---:|---:|---:|
| [ONNX CPU](docs/v4-onnx.json) | 0,03914846 °C | 26,34 ms | 27,99 ms | 1 Hz |
| [TIDL 16 bit](docs/v4-tidl16.json) | 0,03914846 °C | 27,65 ms | 29,31 ms | 1 Hz |

Her iki koşuda da ağ yalıtımı doğrulandı. Gecikmeler 591 tam pencerenin güncelleme süresidir. Sensör bekleme, ekran çizimi ve oturum açma hariçtir. Prova sırasında ayrı bir canlı kayıt açıktı. Girdi saniyede bir sensör ölçümüdür. Görüntü işlenmediği için FPS raporlanmadı.

TIDL seçildiğinde CNN’in dört işlemi C7x üzerinde çalışır. Seçilen CNN çıkışları nem tahminine katkı verir. Sıcaklık hesabı, Ridge, LSTM, komşu araması ve uyarılar CPU’da kalır. Bu yüzden sıcaklık hataları aynıdır. Bu ağda ONNX CPU daha kısa sürdüğü için varsayılan olarak seçildi. [Derleme ve donanım deneyleri](docs/tidl.md)

### İkinci kartta ne değişti?

| +30 sn MAE | Hedef | Son sıcaklığı koru | V3 | V4 |
|---|---:|---:|---:|---:|
| Kart A · 600 ölçüm | 561 | 0,05948 °C | 0,05960 °C | **0,03915 °C** |
| Kart B · 10.000 ölçüm | 9.961 | 0,06332 °C | 0,04764 °C | **0,04143 °C** |

Kart B’nin tüm kaydı bilgisayarda ONNX CPU ile tekrar oynatıldı. İlk 1.000 ölçüm ayrıca O1’de her yürütücüyle ikişer kez sınandı. Güncelleme ortalaması ONNX CPU’da 26,80 ms, TIDL 16 bitte 28,03 ms oldu. [Motor ölçümleri](docs/kart-b/motorlar.json)

### Uyarıların karşılığı

Bir uyarı yalnızca 1–30 saniye sonraki tek bir artışla eşleşebilir. Kayıt bittiğinde takip süresi dolmamış eşleşmesiz uyarılar açık kalır. Ön süre ortalaması yalnız eşleşen uyarıları kapsar.

| Kayıt ve yöntem | Yakalanan | Kaçan | Yanlış | Açık | Ön süre |
|---|---:|---:|---:|---:|---:|
| Kart A · V4 | 4 / 4 | 0 | 0 | 1 | 24,25 sn |
| Kart B · V4 | 76 / 81 | 5 | 4 | 0 | 22,78 sn |
| Kart B · Son artıştan 102 sn sonra uyar | 76 / 81 | 5 | 2 | 0 | 18,95 sn |

Kart B’de V4 basit zamanlayıcıyla aynı sayıda olayı ortalama **3,83 saniye daha erken** yakaladı. İki ek yanlış uyarı verdi. Düzenli çevrimlerde yanlış uyarı maliyeti yüksekse zamanlayıcı tercih edilebilir. [Olay eşleşmeleri](docs/kart-b/surekli.json) · [Nem, diğer tahmin süreleri ve bileşen deneyleri](docs/deneyler.md)

### Araştırma sürümleri

[V5](docs/v5/README.md) ve [V6](docs/v6/README.md) bilgisayarda denendi. Üç eski kayıttaki 5.783 ortak hedefte V4, V5 ve V6 hataları sırasıyla 0,036268, 0,033608 ve 0,033611 °C oldu. V5 ve V6, 45 artışın 43’ünü yakaladı. Bu kayıtlar geliştirme sırasında görüldü. V6’nın değişen ritimdeki avantajı yapay deneyle sınırlı. Jüri komutu ve canlı demo V4 kullanır.

[Çevrimdışı karşılaştırma panelini](docs/v6/oturum.html) indirip tarayıcıda açın. Örnek, Kart B’nin 1.800 ölçümünün tekrar oynatımıdır. [Kendi kaydınızı açma ve doğrulama](docs/tekrar.md)

## Demo videosu

72 saniyelik kesintisiz V4 kaydında O1, HDC2010’dan canlı veri alır. Sabitlenen tahmin, 30 saniye sonra gelen gerçek ölçümle karşılaştırılır. Test dosyası oynatılmaz.

[Canlı panel](src/demo.py) · [Gösterim adımları](docs/README.md) · [Anlatım metni](docs/anlatim.md)

**YouTube** — Bağlantı bekleniyor.

## Bu yarışmadaki katkı

Bu proje yarışma için geliştirildi. Sensör kayıtlarını topladık, modelleri eğittik, son artışın zamanını kullanan komşu modelini geliştirdik ve iki kartta sınadık. CNN’i TIDL için derleyip CPU ile karşılaştırdık. İDA veya saha deneyi yapılmadı.

## Kullanılan yapay zekâ araçları

OpenAI Codex’i problem tanımı, veri toplama, eğitim, kod geliştirme, analiz, test, arayüz, demo hazırlığı ve dokümantasyon için kullandık.

## Takım ve lisans

- **Takım** — Bahrirota · Beş üniversite öğrencisi
- **Takım Kaptanı** — GitHub kullanıcı adı bekleniyor.
- **Üyeler** — Diğer dört üyenin GitHub kullanıcı adları bekleniyor.
- **Danışman** — Yok
- **Lisans** — Kod, modeller ve ölçümler [MIT](LICENSE) lisanslıdır. Hazır model veya üçüncü taraf veri seti kullanılmadı.
- **Kütüphaneler** — [Python standart kütüphanesi](https://docs.python.org/3/license.html) PSF, [NumPy 1.26.4](https://github.com/numpy/numpy/blob/v1.26.4/LICENSE.txt) BSD-3-Clause, [ONNX 1.17.0](https://github.com/onnx/onnx/blob/v1.17.0/LICENSE) Apache-2.0 ve [ONNX Runtime 1.21.0](https://github.com/microsoft/onnxruntime/blob/v1.21.0/LICENSE) MIT lisansı kapsamındadır.
