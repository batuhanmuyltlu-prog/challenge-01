# İkinci kart için değerlendirme planı

15 Aralık 2026 günü ikinci kartta HDC2010 sensöründen saniyede bir sıcaklık ve nem çifti alınacak. SoC sıcaklığı, sistem yükü ve hedef zamana göre okuma gecikmesi yalnızca kayıt kalitesini ve koşulları gösterecek. İlk bölümde Edge AI kurulumu da sistem yüküne dahil. Harici termometre yok. Ölçülen hata, sensörün gelecekteki okumasına göredir.

* Ana deney, önceden sabitlenmiş V4 ile tek sürekli 10.000 satırlık kayıt. Ana metrik 30 saniye ileri sıcaklık MAE. V3, son değer, medyan ve dönem ötelemesi de aynı hedeflerde değerlendirilecek. Uyarılar mevcut 0,08 °C ve 1–30 saniye kurallarıyla eşleştirilecek. Sonuçlar tam sayı, kaçan olaylar, karşılıksız uyarılar, açık pencereler ve eşleşenlerde ön süre olarak verilecek.
* Her 1.000 satırda bir dosya kapanır. Bunlar aynı oturumun parçaları. Eksik satır doldurulmaz. 500 ms üstü gecikmede kaydedici saatini yeniden hizalar. Zamanlama sapması raporlanır.
* O1 üzerinde motorların karşılaştırılması için ilk 1.000 satır tekrar oynatılacak. Her iki motor da aynı veriyi sıfır geçmişle kullanacak.
* Yeni bir uyarı yöntemi denenirse ilk 5.000 satır geliştirme içindir. Son 5.000 satır, yöntem sabitlendikten sonra açılır. Her iki yöntem son bölümde sıfır geçmişle başlar. Kazanç için tamamlanmış pencerelerde F1 artmalı ve karşılıksız uyarı sayısı artmamalı. Olay yoksa yakalama başarısı hakkında hüküm verilemez. Aynı oturumun devamı bağımsız kart doğrulaması sayılmaz.
* Yeni yöntem araştırma amaçlıdır. Yarışmanın ana modeli, test dizini ve motor tercihi aynı kalır.

## Aday sabitleme

Saat 16.17 itibarıyla ilk beş dosya incelendi. Diğer dosyalardaki sensör değerlerini açmadan adayın sürümünü sabitledik. Özetler yerel bütünlük denetimi sağlar. Bağımsız zaman damgası yoktur.

İlk olaydan önceki kararı değiştiriyoruz. Son beş ölçümden en az üçünde, güncel örnek dahil, yedi fazın tümü oy vermeli ve beklenen artış en az 0,04 °C olmalı. İlk olaydan sonra V4 uyarılarına dönülür. İlk 3.000 örnekte altı oyla da deneme yapıldı. Bu nedenle ilk yarı yalnızca geliştirme verisidir. Ek olarak 30 saniye ileri sıcaklık için daha önce ölçülmüş en az üç uyumlu çevrimin değişim medyanı V4 ile eşit ağırlıkta birleştirilir. Karşılaştırma için basit bir zamanlayıcı son hızlı artıştan 102 saniye sonra uyarır.

Tek kesintisiz yarıda yalnız bir başlangıç bulunduğundan, ek duyarlılık ölçümü olarak son beş blok ayrıca ayrı ayrı sıfır geçmişle değerlendirilecek. Bunun sonucu birincil kararı değiştirmez. Aynı ölçümler ikinci kez örnek sayısına eklenmez.
