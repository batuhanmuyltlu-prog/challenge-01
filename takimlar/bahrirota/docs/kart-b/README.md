# İkinci kartta 10.000 ölçüm

15 Aralık 2026'da farklı bir T3 Gemstone O1 üzerinde sabit V4, 81 hızlı sıcaklık artışının **76'sını ortalama 22,8 saniye önce** işaretledi. Beş artışı kaçırdı ve dört karşılıksız uyarı verdi. 30 saniye ileri sıcaklık hatası V3'e göre %13,0 ve son okumaya göre %34,6 azaldı.

## Kayıt kalitesi ve kapsam

HDC2010 sensöründen 14.52.34 ile 17.39.13 TSİ arasında tek oturumda saniyede bir sıcaklık ve nem çifti okuduk. İlk ve son gözlem arasında 9.999 saniye var. Sıcaklık 36,80–37,95 °C ve bağıl nem %15,52–17,84 aralığındaydı. İlk 1.000 ölçüm sırasında Edge AI kuruldu. İkinci blokta kısa bir CPU provası çalıştı. Bunlar sıcaklık eğrisini etkilemiş olabilir. Kontrollü bir neden sonuç deneyi yapılmadı.

[Ham kayıtlar](ham/) on dosyaya bölündü. Her birinde yerel sıra 0–999. Başlangıçtan itibaren geçen saniye, önceki dosya sayısının 1.000 katı ile yerel sıra toplamıdır. Kartta ve bilgisayarda [dosya özetleri](ham.sha256) eşleşti. Eksik ya da yinelenmiş blok yok. Sensör okuması hedef zamanın medyanda 4 ms, en fazla 9 ms sonrasında bitti. Saat yeniden hizalanmadı. Bu değerler çıkarım süresinden ayrı ölçüldü.

[Kaydedici kodu, IIO katsayıları ve zamanlar](kayit.json) ham sıcaklık ve nemin dönüşümünü belgeler. SoC değeri miliderece, CPU değeri yüzde puanın yüzde biri cinsindedir. İlk CPU örneği hesaplanamadığı için −1 ile işaretlendi. V4 tahmin için sadece HDC2010'u kullanır.

## Sabit V4 ve karşılaştırmalar

Önceki günün [kod ve model özetleri](../v4-kilit.sha256) doğrulandı. Tablodaki bütün yöntemler aynı hedeflere karşı, geleceği görmeden çalıştırıldı. Tam kayıt bilgisayarda ONNX CPU ile değerlendirildi. Pencereler örtüşür. Hedef sayısı bağımsız deney sayısını göstermez.

| Hedef | Adet | Son okuma | V4 |
|---|---:|---:|---:|
| Sıcaklık +1 sn, °C | 9.990 | 0,00889 | 0,00851 |
| Sıcaklık +30 sn, °C | 9.961 | 0,06332 | 0,04143 |
| Sıcaklık +60 sn, °C | 9.931 | 0,08090 | 0,05420 |
| Nem +1 sn, yüzde puan | 9.990 | 0,02595 | 0,02123 |
| Nem +30 sn, yüzde puan | 9.961 | 0,06099 | 0,04958 |
| Nem +60 sn, yüzde puan | 9.931 | 0,07602 | 0,05483 |

+30 saniye sıcaklık MAE diğer yöntemlerde V2 için 0,06733 °C, 120 örnek medyanı için 0,06022 °C, 122 saniyelik dönem ötelemesinde 0,05964 °C ve V3 için 0,04764 °C oldu. V4, 106 örnekte uyumsuzluk işareti verdi. [Tüm ölçütler](v4.json).

### Daha erken haber vermenin bedeli

Beşli sıcaklık medyanı on saniyede en az 0,08 °C yükseldiğinde bir artış saydık. Olaylar arasında 30 saniyeden fazla süre olmalı. Uyarı kendisinden 1–30 saniye sonraki tek bir olayla eşleşebilir. Açık pencere kalmadı. [Olayların saniye bazında listesi](surekli.json).

| Yöntem | Yakalanan | Kaçan | Karşılıksız | Ortalama ön süre |
|---|---:|---:|---:|---:|
| V4 | 76 | 5 | 4 | 22,78 sn |
| Son artıştan 102 sn sonra uyarı | 76 | 5 | 2 | 18,95 sn |

V4'ün yakalama oranı %93,8 ve kesinliği %95,0. Düzenli hareketlerde basit zamanlayıcı da aynı sayıda olayı yakaladı. V4 ortalama 3,83 saniye daha erken uyardı, iki ek karşılıksız uyarı üretti. Karşılıksız uyarının maliyeti yüksekse zamanlayıcı bu oturumda daha avantajlı olabilir. Bu olaylar deneysel sensör hareketleridir. Arıza veya tehlike tanısı yapılmadı.

## Ayrı aday deneyi

[Plan ve karar ölçütü](plan.md) ile [adayın dosya imzaları](aday.sha256) son yarının değerleri incelenmeden kaydedildi. Aday ilk artış öncesinde daha güçlü oy birliği arar ve tamamlanmış çevrimlerdeki değişimlerle sıcaklık tahminini düzeltir. İki bölümün geçmişi ayrı ayrı sıfırlandı. Dolayısıyla sayıların toplamı kesintisiz deneyle aynı olmak zorunda değildir.

| Bölüm | Yöntem | MAE +30 sn | Yakalanan | Karşılıksız | F1 |
|---|---|---:|---:|---:|---:|
| İlk 5.000, geliştirme | V4 | 0,04803 °C | 39/42 | 1 | 0,951 |
| İlk 5.000, geliştirme | Aday | 0,04475 °C | 40/42 | 0 | 0,976 |
| Son 5.000, sınama | V4 | 0,03548 °C | 36/39 | 3 | 0,923 |
| Son 5.000, sınama | Aday | 0,03567 °C | 36/39 | 3 | 0,923 |

**Kararımız V4'ü korumak.** [Son yarıda](iki-yari.json) F1 artmadı ve tahmin hatası biraz yükseldi. Ek olarak son beş dosyayı [ayrı başlangıçlarla](baslangic.json) çalıştırdık. V4 38 olaydan 31'ini, aday 32'sini yakaladı. Karşılıksız uyarılar sırasıyla 4 ve 3, açık pencereler birer adetti. Aynı ölçümlerin yeniden kullanıldığı bu ikinci inceleme ana kararı değiştirmedi.

## Kart üstünde motor deneyi

İlk 1.000 ölçümü, yarışmanın ölçüm aracının ayrı bir çalışma kopyasında test girdisi olarak kullandık. 991 tam giriş penceresi ve 961 sıcaklık hedefi oluştu. [Kurulum sonrası ilk CPU provası](prova.json) kaydedici açıkken yapıldı. Bu provada ortalama 26,91 ms ve P95 28,25 ms ölçtük.

[İlk yeniden başlatma sonrası CPU ölçümü](cpu.json) geçti. İki TIDL denemesinde C7x_2 iletişim kanalı açılamadı. Başarısız denemelerden süre alınmadı. Kartın ikinci açılışında gerekli RPMsg kanalları görüldü. Sensör kaydı tamamlandıktan sonra aynı açılış içinde dört koşu başarıyla çalıştı. Sıra etkisini azaltmak için TIDL, CPU, CPU, TIDL sırasını kullandık. [Ölçüm çıktıları, hata kayıtları ve günlük özetleri](motorlar.json).

| Sıra | CNN motoru | Ortalama | P95 | Sıcaklık +30 sn MAE | Nem +30 sn MAE |
|---:|---|---:|---:|---:|---:|
| 1 | TIDL 16 bit | 27,97 ms | 29,29 ms | 0,07561355 °C | 0,09055571 puan |
| 2 | ONNX CPU | 26,85 ms | 28,09 ms | 0,07561355 °C | 0,09055562 puan |
| 3 | ONNX CPU | 26,74 ms | 27,90 ms | 0,07561355 °C | 0,09055562 puan |
| 4 | TIDL 16 bit | 28,09 ms | 29,34 ms | 0,07561355 °C | 0,09055571 puan |

Her koşuda aynı ilk 1.000 satır kullanıldı. Bu nedenle bu tablodaki hata 10.000 satırın ortalamasından farklıdır. İki koşunun ortalaması ONNX CPU ile 26,80 ms, TIDL ile 28,03 ms. Bu küçük modelde TIDL ile tam güncelleme %4,6 daha uzun sürdü. Süreler sensör bekleme ve ekran çizimini içermez. İki tekrar başka iş yüklerine ilişkin genel bir hız sonucu vermez.

Yarışma aracının dört günlüğünde de ağ yalıtımı doğrulandı. Her iki TIDL koşusunda CNN'in dört işlemi tek alt grafiğe aktarıldı. [Motor kodu](../../src/motor.py) her çağrıda pozitif C7x işlem süresi arar. İki koşuda toplam 1.982 pencere bu denetimden geçti. V4'te CNN katkısı nem yolundadır. Sıcaklık ve uyarılar her iki motorda da CPU'da hesaplanır. Bu nedenle sıcaklık hatasının aynı çıkması beklenir. ONNX CPU varsayılan, TIDL 16 bit seçenektir.

## Tekrarlama

Takım dizininde, ana README'deki Python ortamında çalıştırın. Çıktılar için yeni bir klasör seçin.

```bash
python3 -B training/kart_b.py /tmp/bahrirota-b
python3 -B training/kart_b_kontrol.py
python3 -B src/rapor.py /tmp/bahrirota-b/olcumler.csv /tmp/bahrirota-b/rapor.html
```

İlk komut 10.000 satırı dönüştürür ve tüm kayıt için MAE hesaplar. İkincisi kayıt özetlerini, V4'ü ve aday deneylerini yeniden hesaplayıp karşılaştırır. Son komut etkileşimli kayıt oluşturur. Karttaki ilk bin satırı üretmek için ilk komuta ayrı bir çıktı diziniyle `--blok 1` ekleyin. Gerçek donanım gecikmesi yalnızca O1 üzerinde tekrar ölçülebilir.
