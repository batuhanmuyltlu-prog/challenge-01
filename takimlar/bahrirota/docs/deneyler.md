# V4 · İlk kartın ölçümleri

[Ana sonuçlar](../README.md) · [Deney yöntemi](yontem.md) · [Test kaydının kaynağı](../test-seti/README.md)

Tablolarda sıcaklık hataları °C, bağıl nem hataları yüzde puan cinsindendir. Komutlar depo kökünde çalışır.

## Ana test • 600 ölçüm

[O1 ONNX CPU çıktısı](v4-onnx.json) aşağıdaki değerleri içerir. Son değer, güncel okumayı ileri taşır. Medyan son 120 ölçümü, önceki çevrim 122 saniye önceki eş konumu kullanır. V2 sadece temel modelleri, V3 ayrıca çevrim öğrenimini içerir.

| Hedef | Adet | Son değer | Medyan | Önceki çevrim | V2 | V3 | V4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sıcaklık +30 sn | 561 | 0,05948 | 0,06327 | 0,06477 | 0,06290 | 0,05960 | **0,03915** |
| Sıcaklık +60 sn | 531 | 0,07028 | 0,07020 | 0,06981 | 0,07950 | 0,06346 | 0,06346 |
| Nem +30 sn | 561 | 0,05123 | 0,05033 | 0,06198 | 0,04454 | 0,04984 | 0,04984 |
| Nem +60 sn | 531 | 0,06200 | 0,05814 | 0,06422 | 0,05514 | 0,05718 | 0,05718 |

Ana ölçütte en iyi basit yöntem olan son değere göre hata %34,2 azaldı. Nem tahmininde V2 daha iyi sonuç verdi. +1 saniyelik 590 sıcaklık ve nem tahmininde hata sırasıyla 0,00720 °C ve 0,02333 puandı.

| Ön uyarı (dk:sn) | Ölçülen artış | Kazanılan süre |
|---|---|---:|
| 01:29 | 01:58 | 29 sn |
| 03:36 | 03:58 | 22 sn |
| 05:36 | 05:58 | 22 sn |
| 07:36 | 08:00 | 24 sn |
| 09:38 | Kayıt 09:59'da bitti | Açık |

V3 bu kayıtta dört olaydan üçünü yakaladı, bir karşılıksız ve bir açık uyarı üretti. V4 dört olayı ortalama 24,25 saniye önce yakaladı. Tamamlanan uyarılarda karşılıksız uyarı görülmedi. İlk olayı da hesaba katıyoruz. Olay sayısı genelleme için azdır.

## Model bileşenlerinin etkisi

Komşu modelini koruyup uzun vadeli Ridge, LSTM ve CNN temel tahminleri yerine son okumayı koyduğumuzda sıcaklık hatası 0,03934 °C oldu. Bu küçük fark sinir ağlarının tek başına belirgin üstünlük kurduğunu göstermiyor. Ana kazanım olay zamanını kullanan komşu modeliyle geldi. [Tekrar üretim](../training/kiyas.py).

Ana değerlendirmeden sonra ayrı bir Ridge deneyinde 600 satırı kronolojik olarak ikiye böldük. Eğitim ve test yarılarında 240'ar hedef vardı. Yalnız HDC2010 ile 0,04938 °C, termal bölge değeri eklenince 0,04732 °C, CPU yükü de eklenince 0,05594 °C hata oluştu. Deneyin hedefleri ve modeli farklıdır. V4 ölçüm tablosuyla doğrudan karşılaştırılmaz. Hiçbir sistem sayacını ana modele eklemedik.

Geliştirme sırasında 450 satırda V3 hatası 0,03785 °C, V4 hatası 0,03222 °C oldu. 180 satırlık kayıtta V3 daha iyiydi (0,03864 ve 0,04052 °C). İki kayıtta toplam beş yükselişin dördünü V4 önceden bildirdi. 180 satırlık kayıtta ilk yükselişi kaçırdı.

## Ek canlı kontrol

Yeni [300 saniyelik canlı oturumda](canli300/README.md) model ve uyarı eşiklerini değiştirmedik. 261 hedefte V4 hatası 0,04509 °C, V3 hatası 0,04852 °C ve son değer hatası 0,05425 °C oldu. İlk uyarı 51 saniye erken geldiği için karşılıksız sayıldı. İlk artış kaçtı. İkinci artış 23 saniye önce yakalandı.

İki yeni kayıt ayrı geçmişlerle değerlendirildi. 822 tahminin hedef sayısıyla ağırlıklı ortalaması V3'te 0,05608 °C, V4'te 0,04104 °C çıktı. **Hata %26,8 azaldı.** Altı olayın beşi önceden işaretlendi. Bir kaçan olay, bir karşılıksız uyarı ve bir tamamlanmamış izlem vardı. Bu iki kayıt ilk kartın aynı günkü ölçümleridir.

```bash
python3 takimlar/bahrirota/src/izle.py --mod test --test-seti takimlar/bahrirota/docs/canli300
python3 takimlar/bahrirota/training/kiyas.py takimlar/bahrirota/test-seti/olcumler.csv takimlar/bahrirota/docs/canli300/olcumler.csv
```
