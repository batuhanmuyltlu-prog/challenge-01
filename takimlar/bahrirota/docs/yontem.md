# V4 • Bir uyarı nasıl oluşuyor?

## Operatörün göreceği üç ayrı bilgi

1. Ön uyarı, yakın zamanda hızlı sıcaklık yükselişi beklenirken çıkar. Operatör önümüzdeki 30 saniye boyunca sensör eğilimini ve cihaz iş yükünü birlikte izleyebilir.
2. Isınma eğilimi, son beş sıcaklığın medyanı on saniye önceki beşlinin medyanından en az 0,08 °C yüksekse gözlemlenir. Aynı hareketin iki kez sayılmaması için son artıştan 30 saniyeden fazla geçmiş olmalıdır. Bu deneysel tanımın fiziksel tehlike anlamı yoktur.
3. Tahmin uyumsuzluğu, gerçekleşen son beş adet 30 saniyelik sıcaklık tahmininin en az dördünde mutlak hatanın 0,16 °C'ye ulaşmasıdır. Operatör, bu sırada tahminlere dayanarak karar vermeden önce ölçümleri incelemelidir. Tek saniyelik sıçramalar ve bu uyumsuzluklar, ön uyarı başarısına eklenmez. Durum satırında ısınma ve ön uyarılar önceliklidir. Ayrı uyumsuz alanı CSV'de saklanır.

## Öğrenme

160, 120 ve 420 saniyelik üç oturumdan toplam 523 etiketli pencere ürettik. Bir pencere geçmiş 30 saniyeyi kullanır. Beşer saniyelik altı bloğun medyanını alır, son bloktan farklarını hesaplarız. Girdilerde mutlak saat, kayıt numarası veya gelecekteki sensör değeri bulunmaz. Her örneğe iki hedef atadık.

- 30 saniye sonraki sıcaklığın bugünkü son blok medyanına göre değişimi.
- 4–26 saniye içinde bir hızlı artış görülüp görülmediği.

Her kayıt başında durumu sıfırladık. Bir oturumun sonuyla diğerinin başını birleştirmedik. Etiketleri yalnız eğitim sırasında oluşturduk. K-en yakın komşu yöntemi bu örnekleri ve etiketleri model olarak saklar. Hedefleri tanımlamak için fiziksel arıza kaydı kullanmadık. Kısa pencereler örtüştüğü için bağımsız gözlem sayısı 523 kabul edilemez.

## Çıkarım

Eski [V3 yöntemi](protokol.md) 122 saniyelik öğrenilmiş çevrim, Ridge, LSTM ve CNN ile temel tahminler üretir. Yeni yöntem sıcaklığın 30 saniyelik tahminini ve uyarı kararını değiştirir. +1, +60 ve nem yolları korunur.

İlk 29 örnekte V3 tahmini kullanılır. Sonrasında, canlı pencerenin eğitim örneklerine uzaklığı beş farkın 0,035 °C ile ölçeklenmiş karelerinin ortalamasıdır. Henüz artış gözlemlenmemişse 25 komşu seçilir. Bir artış gözlemlendiğinde sonraki 127 saniye boyunca, eğitim örneğinde de geçmiş bir artış bulunmasını isteriz. Son artıştan geçen sürelerin farkını dört saniyeye bölüp karesini uzaklığa ekleriz. Bu durumda en yakın 15 komşu kullanılır.

Ağırlıklar exp(−uzaklık/2) ile orantılıdır. En yakın uzaklık 1 ile 5 arasında büyüdükçe destek doğrusal biçimde 1'den 0'a iner. Komşu tahmininin V4 içindeki payı olay zamanını kullanırken en çok %90, diğer durumlarda en çok %40'tır. Kalan ağırlık V3'ündür. Komşu oyu ile destek çarpımı artış skorudur. Kalibre edilmiş bir olasılık değildir.

Üç ardışık adımda artış skoru en az 0,60 (olay zamanı yoksa 0,55), beklenen artış 0,035 °C üzerinde ve son 30 saniyedeki sıcaklık aralığı en az 0,02 °C olmalıdır. İlk olay öncesinde ikinci bir yol vardır. Son beş adımın en az üçünde ve güncel adımda V3 çevrim uyumu en az 0,60, en az 4/7 oy ve en az 0,06 °C beklenen artış varsa uyarı verilebilir. Her iki yol için son artıştan ve son uyarıdan 30 saniyeden fazla geçmiş olması gerekir. Bu parametreler geliştirme tercihidir.

Bir uyarı 1–30 saniye sonra gerçekleşen ilk boş olaya bağlanır. Her uyarı ve olay en fazla bir kez eşleşir. Kayıt bittiğinde tam izlenemeyen açık uyarılar kesinliğin paydasına girmez. Başlangıçta kaçan tüm olaylar sayılır. Olay yoksa yakalama oranı, tamamlanmış uyarı yoksa kesinlik tanımsız bırakılır.

## Karşılaştırmalar

[Karşılaştırma betiği](../training/kiyas.py) aynı veri ve hedef anlarında V3 ile V4'ü ve ayrıca V4 içinde uzun vadeli Ridge/LSTM/CNN temel tahminleri yerine son değeri taşıyan sürümü (v4_son) hesaplar. Bu son sürümde hem öğrenilmiş çevrim hem komşu modeli çalışır. Bu karşılaştırmanın tüm öğrenmeyi kaldırdığı iddia edilemez.

[Telemetri deneyi](../training/telemetri.py) yeni kaydı ana değerlendirmeden sonra iki yarıya böler. Her yarının başında 30, sonunda 30 saniye bırakır. Sıcaklık ve nem geçmişiyle Ridge regresyonuna önce en sıcak Linux termal bölgesi, sonra CPU yüzdesi eklenir. Ölçekler ve katsayılar sadece ilk yarıdan hesaplanır. İkinci yarı sabit katsayılarla ölçülür. Bu deney ana modelin girişini veya ağırlıklarını değiştirmez. Tek bir kısa oturumdan nedensellik çıkarılamaz.
