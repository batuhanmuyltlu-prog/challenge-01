> V3 arşivi. Bu deney 450 saniyelik eski kayda aittir. V4 için [güncel sonuçlara](../README.md) bakın.

# Bahrirota CNN • O1 üzerinde CPU ve TIDL

14 Aralık 2026 · AM67A / J722S · Edge AI SDK 11.0 · ONNX Runtime 1.15.0

**Bu modelde en kısa çıkarım süresi ONNX Runtime CPU ile ölçüldü.** Hızlandırıcı kullanılacaksa 16 bit sürüm, CPU çıktısına daha yakın sonuç verdi. Bu ilk deneyden sonra ONNX CPU varsayılan yapıldı. [Güncel iki motorlu uygulama](motorlar.md).

![CNN gecikmesi](gecikme.svg)

## 1. CNN hız karşılaştırması

| Yöntem | Ortalama (ms) | Medyan (ms) | P95 (ms) |
|---|---:|---:|---:|
| ONNX CPU | 0,1061 | 0,1014 | 0,1310 |
| TIDL 8 bit | 0,8248 | 0,8158 | 0,9252 |
| TIDL 16 bit | 0,8288 | 0,8166 | 0,9158 |
| Mevcut Python CPU | 1,0959 | 1,0851 | 1,1287 |

16 bit TIDL medyanı mevcut Python hesabından %24,7 düşük. Aynı ONNX grafiğini CPU'da çalıştırmak ise 16 bit TIDL'den 8,06 kat hızlı. Bu farkın nedeni ayrıca ölçülmedi. Sonuçlar yalnız bu küçük ağ, kart ve yazılım sürümleri için geçerli.

Her yöntem 25 ısınma çağrısından sonra aynı sıradaki 441 pencereyi üç kez işledi. Süre ölçümü hazır girdiden çıktının dönmesine kadardır. ONNX oturumu tek iş parçacığıyla çalıştı. Python ölçümü ufuk.hesap içindeki CNN hesabını kapsar. Oturum kurulumu, veriyi okuma, giriş hazırlama, diğer modeller, çevrim hesabı ve panel kapsam dışıdır. P95, ölçümlerin %95'inin altında kaldığı süredir. Testler tek kartta sıralı yapıldı.

## 2. CNN tahmin hatası

Ortalama mutlak hata (MAE) küçüldükçe tahmin iyileşir. Sıcaklık °C, bağıl nem yüzde puanıdır. +30 saniye için 411, +60 için 381 hedef vardır. Bunlar aynı kaydın örtüşen pencereleridir.

| Yöntem | +30 sıcaklık | +30 nem | +60 sıcaklık | +60 nem |
|---|---:|---:|---:|---:|
| ONNX CPU | 0,054878 | 0,047589 | 0,080033 | 0,060658 |
| TIDL 8 bit | 0,054997 | 0,047695 | 0,080011 | 0,060805 |
| TIDL 16 bit | 0,054879 | 0,047590 | 0,080032 | 0,060659 |

441 pencere ve dört normalize çıkışta ONNX CPU ile ortalama mutlak fark 8 bitte 0,011230, 16 bitte 0,004716. En büyük fark sırasıyla 0,045607 ve 0,018849. Bu değerler yöntemlerin birbirine yakınlığını gösterir. Yukarıdaki tablo gerçek sensör hedeflerine göre hesaplandı.

## 3. Birleşik V3 üzerindeki etki

| CNN dalı | +30 sıcaklık | +30 nem | +60 sıcaklık | +60 nem |
|---|---:|---:|---:|---:|
| ONNX CPU | 0,03784909 | 0,03581655 | 0,03790121 | 0,03510504 |
| TIDL 8 bit | 0,03784909 | 0,03580796 | 0,03790121 | 0,03512830 |
| TIDL 16 bit | 0,03784909 | 0,03581650 | 0,03790121 | 0,03510512 |

Kartın ürettiği CNN çıktıları sırasıyla V3'te yeniden oynatıldı. Çevrim hesabı ve diğer dallar sabit kaldı. V3, +30 sıcaklık için LSTM, +60 sıcaklık için Ridge ve iki nem hedefi için CNN kullanıyor. Bu nedenle sıcaklık sonuçlarının aynı kalması beklenir. +30 nemde 8 bitin küçük avantajı +60 nemde sürmedi. Tek kayıttan genel doğruluk üstünlüğü çıkarılamaz.

## 4. Yöntem ve sınırlar

- İlk derlemede beş ONNX işlemi C7x üzerinde çalıştı. Çıkışlar yaklaşık ±0,347'de kırpıldı. İkinci derlemede daha geniş aralık kullandık. Kartta iki sürüm de aynı girişe farklı tekrarlarda farklı sonuçlar verdi. Bu değişimin donanımsal nedeni belirlenmedi.
- Son derlemede zaman eksenindeki evrişimi seyrek bir ağırlık matrisine açtık. Sekiz konumun ortalamasını çıkış ağırlıklarına dağıttık. Öğrenilmiş parametreleri yeniden eğitmedik. CPU üzerinde 703 kayıt penceresi ve 1.000 sentetik girdide özgün ağla en yüksek normalize fark 0,000000477 oldu.
- Kalibrasyon için 160 eğitim satırından çıkarılan 151 pencerede en büyük mutlak ağ çıktısını veren dört pencere seçildi. Girdiler 1,35 ile çarpılıp ön işlemenin [-3, 3] sınırlarına kırpıldı. 450 satırlık test kaydı kalibrasyona girmedi. İlk donanım testlerini gördükten sonra işlem düzeni değiştirildiği için son karşılaştırma aynı kayıt üzerinde yapılan bir mühendislik deneyi niteliğindedir. Bağımsız genelleme için yeni bir kayıt gerekir.
- TIDL araçları 11_00_06_00 ve C7x hedefi 11_00_00_00 kullanıldı. Son grafikte Flatten, Gemm, Relu ve Gemm işlemlerinin 4/4'ü tek alt grafiğe aktarıldı. İki TIDL sürümünde de ilk turun 441 çağrısının her birinde TI alt grafik işlem süresi pozitifti. Her üç turda da aynı girdinin çıktı farkı sıfırdı. Önceki iki deney dahil sonuçlar [kart özetinde](o1-olcumler.txt) ve [CSV tablosunda](kiyas.csv) bulunuyor. Üçüncü deney son sürümdür.
- Bu karşılaştırma resmî jüri değerlendirmesi veya canlı uygulamanın uçtan uca hız testi değildir. Çalışma zamanında ağ erişimi gerekmez.

[T3 sürüm açıklaması](https://community.t3gemstone.org/t/uzaktan-erisim-kartlarinda-edge-ai-paketi-t3-gem-o1-edgeai-kurulu-degil/984) · [TI ONNX Runtime örneği](https://github.com/TexasInstruments/edgeai-tidl-tools/blob/11_00_06_00/examples/osrt_python/ort/onnxrt_ep.py)
