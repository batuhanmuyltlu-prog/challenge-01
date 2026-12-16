# V5 ile 30 saniye ileri sıcaklık tahmini

**V5 araştırma adayıdır.** Kod ve eğitim bilgisayarda çalıştırıldı. O1 üzerinde doğrulanan sürüm V4'tür. Yarışmanın standart komutu ve önceki demo V4'ü kullanır. Aşağıdaki tablo, arşivdeki üç kaydın yeni karşılaştırmasıdır. Önceki 10.000 satırın tümü ile yapılan V4 deneyine ait sayılarla doğrudan karşılaştırılmamalıdır.

## Bulgular

V5 üç kayıtta da daha düşük ortalama mutlak hata verdi. Gözlemi 30 saniye ileri taşıyan yöntem ve yalnızca çevrimi öğrenen ayrı bir regresyon aynı hedeflerde değerlendirildi. Değerler °C cinsindendir.

| Kayıt | Hedef | Son okuma | Sadece çevrim | V4 | V5 |
|---|---:|---:|---:|---:|---:|
| Kart A, ana 600 | 561 | 0,05948 | 0,03580 | 0,03915 | 0,03554 |
| Kart A, ek 300 | 261 | 0,05425 | 0,04045 | 0,04509 | 0,03928 |
| Kart B, son 5.000 | 4.961 | 0,06290 | 0,03476 | 0,03548 | 0,03309 |
| Hedef sayısıyla ağırlıklı | 5.783 | 0,06217 | 0,03512 | 0,03627 | **0,03361** |

V4'e göre hata %7,3, yalnız çevrimi öğrenen regresyona göre %4,3 azaldı. B kartı ağırlığın yaklaşık %86'sını oluşturuyor. Hata aynı HDC2010 sensörünün gelecek okumasına göredir. Harici bir termometre ile mutlak doğruluk ölçülmedi.

| Uyarı kararı | Yakalanan / 45 | Yanlış | Kaçan | Açık | Eşleşenlerde ortalama ön süre |
|---|---:|---:|---:|---:|---:|
| Sabit 102 saniye | 40 | 2 | 5 | 1 | 18,98 sn |
| Uyarlanan süre, 20 sn önce | 42 | 2 | 3 | 1 | 19,76 sn |
| Uyarlanan süre, 23 sn önce | 42 | 2 | 3 | 1 | 22,76 sn |
| V4 | 41 | 4 | 4 | 1 | 22,98 sn |
| V5 | **43** | **2** | **2** | 1 | 22,81 sn |

V5'in en güçlü zamanlayıcıya göre ek yakaladığı tek olay, A kartının ana kaydındaki ilk artıştır. B kartının ikinci yarısında her ikisi de 39 olayın 38'ini yakaladı ve ikisi de iki yanlış uyarı verdi. İki V4 kaçırmasını ikinci çevrim zamanlayıcısı telafi etti. Olay sayısı bakımından katkı sınırlı. En tutarlı kazanç sıcaklık tahmininde. Uyarı zamanlaması ve sıcaklık regresyonu ayrı değerlendirilmelidir.

## Nasıl çalışıyor?

- [V4](../yontem.md) her saniye çalışır. V5 son dokuz artıştan en fazla sekiz aralığı tutar. Öğrenilen 122 saniyelik dönemin bir, iki veya üç katına 0,12 dönemden yakın aralıkları kat sayısına böler ve medyanını kullanır. Bu sayede eksik bir artış çevrimi iki katına çıkarmaz.
- [Tahmin](../../src/v5.py) V3 ve V4 tahminlerinin anlık sıcaklıkla farklarını, sabit terimi ve altı sinüs-kosinüs çiftini kullanır. İlk artıştan önce ve iki dönemden uzun süre artış görülmezse faz terimleri sıfırlanır. Ağırlıklı Ridge regresyonu V4'ün 30 saniyelik hatasını düzeltmeyi öğrenir. Yalnız çevrim modeli aynı eğitim verisini kullanır ve V3/V4 tahminlerini görmez.
- Uyarı için ilk çevrimde daha güçlü faz uzlaşması aranır. Sonraki çevrimlerde V4'ün örüntü kararı kullanılır. En az üç artıştan sonra bir çevrim atlanırsa ikinci çevrime 20 saniye kala zamanlayıcı devreye girebilir. Son 30 saniyede sıcaklık aralığı 0,02 °C'nin altındaysa uyarı bastırılır. Regresyonun tek başına uyarı başarısını artırdığı iddia edilmez.
- [Olay kuralı](../../src/dongu.py) bütün yöntemlerde aynıdır. Beşli sıcaklık medyanının 10 saniyede en az 0,08 °C yükselmesi ve önceki artıştan 30 saniyeden fazla geçmesi gerekir. Her uyarı kendisinden 1–30 saniye sonraki tek bir artışla eşleşir. Son eksik pencere ayrıca sayılır.
- Hata aralığı yalnız hedef zamanı gelmiş son 300 mutlak hatanın yüzde 90'lık diliminden hesaplanır. 60 gerçekleşmiş hatadan sonra gösterilir. Üç kayıttaki 5.516 uygun hedefin %89,2'si aralıktaydı. Bu geçmişe dayalı bir gösterge, garanti vermez.

## Veri ayrımı ve sınırlar

[Eğitim](../../training/v5_egit.py) için A kartındaki 160, 120, 420, 450 ve 180 satırlık kayıtları ve B kartının ilk 5.000 satırını kullandık. Altı kayıttan toplam 6.096 örtüşen hedef çıktı. İlk üç oturum V4'ün eğitiminde de kullanılmıştı. Sonuçlarda her kayıt başında geçmiş sıfırlandı. İlk tahmin 9. saniyede üretildi. 30 saniyelik ilk hedef 39. saniyede gerçekleşti.

A600, A300 ve B'nin ikinci yarısı ağırlık eğitimine girmedi. Geliştirme sırasında bu kayıtların sonuçları incelendi ve farklı değişkenler, eşikler ve regresyon ayarları denendi. Bu yüzden bunlar geriye dönük geliştirme sonuçlarıdır. B'nin iki yarısı aynı oturumdandır. Gerçek arıza, düzensiz iş yükü altında üstünlük ve yeni kartlara genelleme henüz gösterilmedi.

## Yeniden üretim

Takım dizininden, [ana kurulumdaki](../../README.md) Python ortamında çalıştırın. Çıktı dosyaları için yeni adlar kullanın.

```bash
python3 -B training/v5_egit.py /tmp/v5-yeni.json
python3 -B -m unittest discover -s training
python3 -B training/v5_kiyas.py --panel /tmp/v5-panel.html
python3 -B src/v5.py --test test-seti/olcumler.csv
```

Eğitim betiği ayrı bir dosya üretir. Otomatik test, yeniden hesapladığı ağırlıkları model dosyasıyla karşılaştırır. [Kayıt bazında tam sonuçlar](sonuclar.json) uyarıların saniyelerini ve kaynağını içerir.

## Sonraki kart için önceden belirlenen deney

O1'de takım klasöründen tek bir canlı kayıt açın. Referans Edge AI ortamının kurulu olduğu varsayılır.

```bash
source /opt/t3-edgeai-env
sha256sum -c docs/v4-kilit.sha256 && sha256sum -c docs/v5/kilit.sha256
python3 -B src/v5.py --canli yeni-oturum.csv --adet 3600
```

Her saniye bir sensör okumasından bütün yöntemler çalışır. Çıktı CSV ve yanında .csv.json dosyasıdır. Mevcut dosya üzerine yazılmaz. Süre, V4 ve V5'in birlikte hesaplanmasını kapsar. Canlı hesap tam hassasiyetli, arşivdeki sıcaklık ve nem altı ondalıklıdır. Çok yakın eşleşmelerde tekrar sonuçları az farklı olabilir. Bilgisayardaki canlı kayıt testi yapay sensör girdisiyle yapıldı.

En az iki yeni oturumda ayarları değiştirmeden her oturumun 30 saniye MAE değerini, uyarı sayısını ve P95 süresini ayrı bildirin. Karar için V5 her oturumda V4 ve yalnız çevrim regresyonundan düşük hata vermeli. V4'ten fazla yanlış uyarı veya daha az yakalama varsa uyarı değişikliğini ayrıca değerlendirin. 23 saniye önce uyaran zamanlayıcıyla farkı da gösterin. Bu, takımın kendi karar ölçütüdür.
