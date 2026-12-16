> V3 arşivi. Bu deney 450 saniyelik eski kayda aittir. V4 için [güncel sonuçlara](../README.md) bakın.

# Deney düzeni ve sınırlar

## Araştırma sorusu

Kart çevresinde tekrar eden küçük ısı değişimleri görüldüğünde daha uzun geçmişten öğrenilen bir profil, 30 saniye sonraki sıcaklığı son ölçümden daha iyi tahmin eder mi? İkinci soru, bir hızlı artış başlarken önceden gözlenebilir işaretler bulunup bulunmadığıdır.

Birincil ölçüt önceki sürümle aynı sıcaklık MAE'sidir (+30 sn). Verilerin tek kart ve tek güne ait olması, sonucun geçerli olduğu koşulları sınırlar. Kartta hangi sürecin veya ortam etkisinin değişimleri oluşturduğu bilinmiyor.

## Verinin ayrımı

| Kayıt | Rol | Durum |
|---|---|---|
| 160 çift | Ridge, LSTM ve CNN için öğrenme ve kısa hata eşiği | Eğitim |
| 80 çift | İlk prototipin arşivi | Yeni seçime katılmadı |
| 120 çift | V2 yöntem seçimi | Geliştirme |
| 420 çift | V2'nin eski testi, V3'ün profil öğrenimi ve uyarı ayarı | Geliştirme |
| 450 çift | Daha sonraki ayrı bir oturum, 1 Hz | Yeni test |
| 180 çift | Model değişmeden sonraki canlı çalıştırma | Ek kontrol |

450 ölçümlük kaydın toplanması geliştirme sırasında başladı. Veri çiftleri değerlendirme kodu ve modeller için [SHA-256 listesi](kilit.sha256) oluşturulduktan sonra aktarıldı. Liste ilk V3 deneyindeki dosyalara aittir. Motor değişikliğinden sonraki dosyaların ayrı [güncel özetleri](surum.sha256) vardır. Liste yerel bir bütünlük denetimidir. Harici zaman damgası değildir. Kayıtların her birinde geçmiş sıfırdan başlar. Eğitimden bir başlangıç dizisi veya duvar saati bilgisi taşınmaz.

## Modelin karar süreci

1. Eğitimde beşli medyanla yumuşatılmış sıcaklık dizisinde 70–160 saniye arası gecikmeleri aynı zaman aralığında karşılaştırıyoruz. 0,20 °C ile kırpılmış mutlak farkın ortalamasını en aza indiren gecikme 122 saniye çıktı. Bu süre her kartta sabit varsayılmaz.
2. Eğitim dizisinin aynı çevrim konumuna düşen örneklerinden kanal başına medyan profil elde edilir. Seviyeden bağımsız olmak için profilin medyanı çıkarılır. Profil 122 sıcaklık ve 122 nem değerinden oluşur.
3. Canlı aşamada son 122 değere kadar geçmişi, son örnekten geriye doğru beşli bloklara ayırıyoruz. Her olası konumu geçmiş sıcaklık bloklarıyla hizalıyoruz. Seviye farkını medyanla düzeltiyoruz. En az hatalı yedi konum +30 ve +60 saniye için ayrı tahminler üretiyor. Tahminlerin medyanı kullanılıyor.
4. Isınma sonrasındaki seviyeyi alışılmadık ölçüde değiştiren bir ortamda ve zayıf eşleşmede profilin ağırlığı düşer. Kullanılan uyum skoru, gözlem uzunluğu, sabit medyana göre hata kazanımı, eşleşme hatası ve seviyenin kararlılığı ile belirlenir. Bu skor olasılık değildir.
5. Başlangıçta yakın geçmiş ve V2 tahminleri, geçmiş büyüdükçe blok medyanı temel alınır. Çevrim tahmininin sıcaklıktaki ağırlığı uyum skorudur. Nem daha düzensiz davrandığı için en fazla 0,55 ağırlık alır. Kararlı seviyede 80 örnek birikince temel modeldeki V2 payı sıfırlanır. +1 saniye Ridge tahmini çalışmaya devam eder. İleri tahminlerde tam geçmiş varken sinir ağlarının etkisi sınırlıdır. Kesin katsayılar [dongu.py](../src/dongu.py) içinde bulunur. Bu katsayılar geliştirme tercihidir. Fiziksel sabitler değildir.
6. Bir saniyelik çıktı eski Ridge modelinden gelir. Sistem sayaçları gözlem amacıyla kullanılır. Değerlendirme dosyasının tamamı belleğe alınsa da tahmin yordamına sırayla yalnızca mevcut sıcaklık ve nem çifti verilir. Tahmin t+h geldiğinde denetlenir.

## Olayları puanlama

- Bir **hızlı artış** t anındaki son beş sıcaklığın medyanı ile on saniye önceki beşli medyan arasındaki farkın en az 0,08 °C olmasıdır. İlk hesaplama t=14'te yapılır. Bir artıştan sonraki 30 saniye boyunca aynı hareket yeniden sayılmaz.
- Bir **ön uyarı** için yedi konumun en az beşi izleyen 25 saniye içinde benzer bir on saniyelik yükseliş göstermeli. Uyum en az 0,50 ve 30 saniyelik tahmin son beş gözlemin medyanından en az 0,04 °C yüksek olmalı. Üç koşul art arda üç kez sağlanmalıdır. Son uyarının ve son artışın üzerinden 30 saniyeden fazla geçmiş olmalıdır.
- Uyarıdan 1–30 saniye sonra gelen ilk eşleşmemiş artış eşleştirilir. Tam 30 saniye dahil edilir. Aynı saniye kabul edilmez. Uyarısız kalan artışlar, başlangıç evresi dahil, kaçan olaydır. Sonraki 30 saniyesi gözlenmiş ama eşleşmemiş uyarı karşılıksızdır. Sonu eksik pencerede henüz eşleşmemiş uyarılar ayrı tutulur.
- Bu olay tanımı sensör hareketini tarif eder. 0,08 °C deney için seçildi. Ortam tehlikesi, cihaz arızası veya mutlak sıcaklık sınırı hakkında karar vermez. Bir saniyelik eşik aşımları ayrıca raporlanır ve ön uyarı başarılarına eklenmez.

## Karşılaştırmalar

Aynı başlangıç süresini ve aynı hedefleri tüm yöntemlerde koruyoruz. Son ölçümü taşıma, son 120 ölçümün medyanı, bir önceki çevrimin aynı konumundaki değer ve önceki V2 aynı akışta hesaplanır. Önceki çevrim henüz yoksa o yöntemde son değer kullanılır. Kıyas komutunda ek olarak her bir model ile beşli medyan gösterilir. İki zaman ufkunun sırası sıcaklık +30, nem +30, sıcaklık +60, nem +60 şeklindedir.

Yakın tahminler örtüşen geçmişi paylaşır. Yüzlerce tahmin, yüzlerce bağımsız olay anlamına gelmez. Pencereleri rastgele karıştırmak sonuçları olduğundan daha iyi gösterebilirdi. Saatler ve kartlar arasında ayrı testler, etiketli saha kayıtları ve farklı çevrim süreleri sonraki doğrulamalar için gereklidir.

## Başlangıç süresinin etkisi

450 örneklik kaydı hedefin gerçekleştiği saniyeye göre 90 saniyelik beş bölüme ayırdık. Tahminler sürekli akıştan alınır, model bölüm başında sıfırlanmaz. +30 saniyelik sıcaklık MAE değerleri °C cinsindendir.

| Hedef zamanı (sn) | Adet | Son ölçüm | V2 | V3 |
|---|---:|---:|---:|---:|
| 0–89 | 51 | 0,03515 | 0,03633 | 0,03526 |
| 90–179 | 90 | 0,06255 | 0,07025 | 0,06697 |
| 180–269 | 90 | 0,06736 | 0,07327 | 0,05250 |
| 270–359 | 90 | 0,05740 | 0,05689 | 0,02014 |
| 360–449 | 90 | 0,04319 | 0,03975 | 0,01326 |

V3 ilk iki bölümde son ölçüm yöntemini geçemedi. Son üç bölümde iki karşılaştırmadan da düşük hata verdi. Ön uyarı olmadan gerçekleşen ilk artış da ilk bölümdeydi. Yeterli geçmişin birikmesi ve ortamın o sıradaki değişimi birbirinden ayrıştırılamaz. Ana sonuç başlangıcı da içerir. Bu bölümleme ek bir incelemedir.
