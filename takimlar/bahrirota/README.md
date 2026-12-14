<!--
README şablonu. Köşeli parantezli alanları doldurun ve bu açıklamayı silin.
README Türkçe yazılır (şartname md. 3: yarışmanın resmî dili Türkçedir).

Aşağıdaki başlıklar, şartnamenin repoda belirtilmesini istediği bilgileri kapsar: kurulum ve çalıştırma adımları,
başarım metriği ve gerekçesi, veri setinin niteliği, hızlandırıcıda ve CPU'da çalışan kısımlar, kullanılan üçüncü
taraf model, veri seti ve kütüphanelerin lisansları. Jüri Heyeti'nin aradığı bilgiyi her repoda aynı yerde
bulabilmesi için başlıkları silmeyin.

Repoda ad soyad gibi kişiyi tanımlayabilecek bilgi bulunmamalıdır (şartname md. 8).

Bu klasörü takimlar/<takim-adi>/ olarak kopyalayın. Klasör yapısı:
  README.md          bu dosya
  LICENSE            referans repodaki lisans; lisans türünü değiştirmeyin
  degerlendir.sh     modeli test-seti/ ile çalıştırıp sonuc.json yazan betik (olcum/README.md)
  kurulum.sh         isteğe bağlı: requirements.txt ve apt.txt dışındaki kurulum adımları (ör. model derleme)
  src/               kart üzerinde çalışan uygulama ve çıkarım kodu
  model/             model dosyaları (repo dışında barındırılacaksa HuggingFace/Kaggle bağlantıları indir.txt'de)
  training/          eğitim, ince ayar ve dönüştürme betikleri
  test-seti/         Jüri Heyeti'nin modeli test etmesi için gereken test verisi
  requirements.txt   Python bağımlılıkları, sürümleriyle
  apt.txt            varsa sistem paketleri, sürümleriyle
  docs/              düzenek fotoğrafları, şemalar
-->

# [Proje adı]

[Bir cümlelik özet.]

## Problem ve kullanım senaryosu

[Çözülen problem ve uygulamanın bulut ya da bilgisayar yerine kart üzerinde (uçta) çalışmasının gerekçesi.]

## Donanım düzeneği

[Kullanılan kamera, mikrofon ya da sensör, model adı, bağlantı şekli (MIPI CSI, USB, I2C, kart üstü sensör vb.).]

## Kurulum ve çalıştırma

Referans ortam: T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) + t3-gem-o1-edgeai 11.0.

Kurulum tamamlandıktan sonra uygulama internet bağlantısı olmadan çalışmalıdır.

```bash
# Kurulum (requirements.txt, apt.txt, varsa model dosyalarının indirilmesi ve kurulum.sh)
[komutlar]

# Uygulamayı çalıştırma
python3 src/tahmin.py --mod canli

# test-seti/ ile değerlendirme (repo kök dizininden; degerlendir.sh'ı çalıştırır)
sudo python3 olcum/calistir.py --takim bahrirota
```

## Model

- **Mimari:** 2 Katmanlı Çok Katmanlı Algılayıcı (MLP: 8 -> 16 -> 3, ReLU aktivasyonlu)
- **Model biçimi:** ONNX (Opset 13)
- **Model dosyaları:** `model/imu_anomali.onnx` (repo içerisinde yer almaktadır)
- **Görev türü:** Çok sınıflı sensör verisi sınıflandırma ve donanım anomali tespiti
- **Başarım metriği ve gerekçesi:** Macro-F1; normal çalışma ile mekanik titreşim ve termal/darbe anomali sınıfları arasındaki dengeli başarımı ölçmek için seçilmiştir.
- **Eğitim verisi:** T3 Gemstone O1 kart üstü ICM-20948 (9-eksen IMU) ve HDC2010/termal sensör çalışma aralıkları referans alınarak üretilen 3 sınıflı (Normal, Mekanik Titreşim, Termal/Darbe) 900 örneklik sentetik sensör veri seti.
- **Test verisi:** `test-seti/imu_test.csv` dosyasında her sınıftan 100 örnek olmak üzere toplam 300 etiketli satır bulunur; eğitim verisinden bağımsız rastgele örnekleme ile ayrılmıştır.(https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats)) ve eğitim verisinden nasıl ayrıldığı]
- **Eğitim süreci:** Yerel ortamda `training/egit_ve_export.py` betiği ile 35 epoch, 0.08 öğrenme oranı ve L2/ölçekleme normalizasyonu kullanılarak eğitilmiş ve Opset-13 ONNX formatına aktarılmıştır.
- **Hızlandırıcıya derleme:** ONNX Runtime (`t3-gem-o1-edgeai` 11.0 SDK) üzerinde `TIDLExecutionProvider` aracılığıyla çalışma zamanında otomatik derlenmektedir.
- **Hızlandırıcıda / CPU'da çalışan kısım:** `Gemm` ve `Relu` katmanları `TIDLExecutionProvider` üzerinde, giriş ölçekleme ve `argmax` son işleme adımları CPU üzerinde çalışmaktadır.
- **Hazır model kullanıldıysa:** Hazır model kullanılmamıştır; model `training/egit_ve_export.py` ile sıfırdan eğitilmiştir.

## Sonuçlar

`olcum/calistir.py` ile `test-seti/` üzerinde elde edilen başarım sonuçları aşağıdadır (donanım gecikme ve FPS metrikleri uzaktan erişim kartı oturumu sonrasında güncellenecektir):

| | Değer |
|---|---|
| Macro-F1 | 1.0000 |
| FPS | |
| Gecikme ortalama / p95 (ms) | |

Uzaktan erişim kartı oturumunda `TIDLExecutionProvider` ve `CPUExecutionProvider` karşılaştırması ölçülerek eklenecektir.

## Demo videosu

Uzaktan erişim kartı oturumu tamamlandığında 30-90 saniyelik kesintisiz canlı çıkarım videosu YouTube (liste dışı) olarak yüklenip bağlantı buraya ve başvuru formuna eklenecektir.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

Kod iskeleti, ONNX dışa aktarma betiği ve dokümantasyon düzenlemesi için yapay zekâ destekli kodlama asistanından yararlanılmıştır.

## Takım ve lisans

- **Takım:** bahrirota
- **Takım Kaptanı:** batuhanmuyltlu-prog
- **Üyeler:** batuhanmuyltlu-prog
- **Danışman:** Yok (Üniversite takımı)
- **Lisans:** Bu repodaki çalışmalar referans repodaki lisans koşullarına tabidir; [LICENSE](LICENSE) dosyasına bakın.
- **Üçüncü taraf model, veri seti ve kütüphaneler:** NumPy (BSD-3-Clause), ONNX Runtime (MIT License)
