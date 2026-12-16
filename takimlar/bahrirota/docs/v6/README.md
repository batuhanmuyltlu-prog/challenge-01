# V6 · Isınma aralığı değişince ne oluyor?

**Karar** — V4, kartta doğrulanmış ana sürüm olarak kalıyor. V5 ve V6 bilgisayarda değerlendirilen adaylar. V6’nın yararı, düzenli bir ritim başka bir düzenli ritme geçtiğinde görüldü. Yeni kart deneyi henüz yapılmadı.

## Üç eski oturum

A kartının 600 ve 300 örneği ile B kartının son 5.000 örneğinde her oturum sıfırdan başlatıldı. B’nin ilk yarısı V5 eğitiminde kullanıldı. Bu kayıtları geliştirme sırasında gördük. Yeni kartta genelleme kanıtı sayılamazlar. +30 saniye tahmini için toplam 5.783 geçerli hedef var. Her hedefin ağırlığı aynı.

| Yöntem | Ortalama mutlak hata (°C) | Yakalanan / 45 | Kaçan | Yanlış | Açık | Ortalama ön süre (sn) |
|---|---:|---:|---:|---:|---:|---:|
| Son sıcaklık | 0,062175 | — | — | — | — | — |
| Son 5 ölçümün medyanı | 0,064010 | — | — | — | — | — |
| Son aralığı tekrarla | — | 35 | 10 | 2 | 1 | 23,03 |
| Uyarlanan zamanlayıcı | — | 42 | 3 | 2 | 1 | 22,76 |
| V4 | 0,036268 | 41 | 4 | 4 | 1 | 22,98 |
| V5 | 0,033608 | 43 | 2 | 2 | 1 | 22,81 |
| V6 | 0,033611 | 43 | 2 | 2 | 1 | 22,81 |

V5 ve V6 uyarı sonuçları aynı. V5’in sıcaklık hatası çok az daha düşük. İkisi de uyarlanan zamanlayıcıdan yalnız bir fazla artış yakaladı.

## Karar mantığı

1. Sensör saniyede bir kez okunur. V4, V5 ve V6 aynı ölçümü ve tek CNN çağrısını paylaşır. Kararlar yalnız o ana dek alınan veriye dayanır.
2. Henüz iki artış yoksa, son 30–60 saniyedeki beşli sıcaklık medyanlarının açıklığı 0,03 °C altında kaldığında V6 uyarıyı susturur ve son beş ölçümün medyanını verir.
3. Son aralık 122 veya 244 saniyeye en fazla 14,64 saniye uzaktaysa V5’in döngüsünü korur. Tek bir uyumsuz aralıkta V5 tahminini gösterir ve uyarıyı bekletir.
4. Son aralık 60–180 saniye arasındaysa ve önceki aralıkla farkı son aralığın %8’ini aşmıyorsa yeni periyot olarak iki aralığın yuvarlanmış ortalamasını kullanır. Önceki çevrimin +30 saniyeye karşılık gelen beşli medyanını bugünkü seviye farkı kadar kaydırır. Bir sonraki artıştan tahminen 23 saniye önce uyarır. Yeni ritim 10 saniyeden fazla gecikirse veya eski ritim iki dönem aşılırsa son medyana döner.
5. V6 uyarıları arasında 30 saniyeden uzun süre gerekir. Olay etiketi, 5 örneklik medyanın 10 saniye önceki medyana göre en az 0,08 °C artması ve önceki artıştan 30 saniyeden fazla geçmesidir. Bir uyarı 1–30 saniye sonraki tek bir artışla eşleşir. Kayıt sonunda süresi dolmamış, eşleşmemiş uyarı açık kalır. Bu ölçüt bir arıza veya tehlike tespiti sağlamaz.

## Yapay stres testi

Her satır beş bağımsız başlangıçla 900’er örneklik dizileri birleştirir. Toplam 36.000 yapay ölçüm var. İlk geliştirme koşularında 17, 83, 251, 607, 1301 kullanıldı. Kural ve üretici sabitlendikten sonra aşağıdaki tablo 2707, 4099, 5603, 7919, 9871 ile üretildi. Aynı senaryo ailelerinin yeni örnekleri kullanıldı. Bunlar fiziksel ölçüm sayısına eklenmez.

| Senaryo | Olay | V5 yakalanan / yanlış | V6 yakalanan / yanlış | Son aralık yakalanan / yanlış | V5 MAE °C | V6 MAE °C |
|---|---:|---:|---:|---:|---:|---:|
| Sakin | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0,00704 | 0,00642 |
| Yavaş değişim | 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0,01823 | 0,01771 |
| Tek basamak | 5 | 0 / 6 | 0 / 0 | 0 / 0 | 0,02272 | 0,01530 |
| Düzenli | 35 | 30 / 0 | 30 / 0 | 25 / 0 | 0,02158 | 0,02186 |
| Döngü duruyor | 15 | 10 / 10 | 10 / 10 | 5 / 5 | 0,02195 | 0,02196 |
| Düzensiz | 36 | 9 / 16 | 5 / 6 | 7 / 8 | 0,04606 | 0,04587 |
| Bir çevrim eksik | 30 | 24 / 5 | 24 / 5 | 10 / 5 | 0,02443 | 0,02479 |
| Periyot değişiyor | 45 | 10 / 0 | 29 / 0 | 30 / 0 | 0,04716 | 0,03182 |

Ritim 119–124 saniyeden 84–90 saniyeye geçtiğinde V6’nın sıcaklık hatası V5’e göre %32,5 düştü. Son aralığı tekrarlayan zamanlayıcı V6’dan bir fazla olayı yakaladı. Düzensiz dizide 10 yanlış uyarı azalırken 4 ek olay kaçtı. Tek basamakta iki aday da ilk artışı önceden göremedi. Döngü tamamen kesildiğinde V6 da iki çevrime kadar beklediği için yanlış uyarılar sürdü. Sakin dizide beşli medyan ve yavaş değişimde son ölçüm V6’dan az hata yaptı.

Son aralık zamanlayıcısı iki gözlenmiş olaydan sonra aralarındaki süreyi tekrarlar. Uyarlanan zamanlayıcı V5’in başlangıç periyodu ve uygun aralıklarının medyanını kullanır. İlki tek, ikincisi en fazla iki gelecek çevrimi işaretler. Her ikisinin hedef ön süresi 23 saniyedir. [Tüm eşleşmeler, açık uyarılar ve hata değerleri](sonuclar.json) içinde eski bant alanları V5’e aittir.

## Tekrar çalıştırma

Takım klasöründe Python 3.10+, NumPy ve ONNX Runtime ile çalıştırın.

```bash
sha256sum -c docs/v6/kilit.sha256
python3 -B src/v6.py --test test-seti/olcumler.csv
python3 -B training/v6_stres.py > /tmp/bahrirota-v6-tekrar.json
python3 -B -m unittest discover -s training
```

macOS üzerinde ilk komutta `shasum -a 256 -c docs/v6/kilit.sha256` kullanın.

## Sonraki O1 deneyi

1. Kart kodunu ve oturum zamanını not edin. İlk 1.800 kesintisiz örneği tek oturum olarak saklayın. Ayarları veriyi gördükten sonra değiştirmeyin. Normal kullanımda çalıştırın. Yapay sıcaklık veya yük uygulamayın.
2. Aşağıdaki komutlar ONNX CPU kullanır. Tam proje kuruluysa isteğe bağlı TIDL 16 bit için iki komuta da `--motor tidl16` eklenebilir. Farklı zamanlarda kaydedilen iki sensör akışından hızlandırıcı doğruluk farkı çıkarmayın.
3. Birincil ölçüt 1.761 hedefte +30 saniye ortalama mutlak hatasıdır. Her yöntem için yakalanan, kaçan, yanlış ve açık uyarılarla ortalama ön süreyi ayrıca bildirin. Geçerli bir oturumda 1.791 CNN çağrısı beklenir. P95 tüm yöntemlerin birlikte hesaplanma süresidir. Sensör okuma ve dosya yazma bu süreye dahil değildir.
4. V6 ancak hata azalır, yakalanan olay sayısı düşmez ve yanlış uyarılar artmazsa yeni bir oturumda tekrar sınanacak. Ritim değişimi gözlenmezse o özellik için canlı kanıt oluşmaz. Tek oturumla ana sürümü değiştirmeyin.

```bash
python3 -B src/v6.py --canli olcum.csv --adet 1800
python3 -B src/v6.py --dogrula olcum.csv
```

Ölçüm 500 ms’den fazla gecikirse veya oturum kesilirse eldeki CSV korunur. Tamamlanmış deneyde ayrıca olcum.csv.json oluşur. İki dosyayı birlikte saklayın. Doğrulama CSV ve V6 betiğinin SHA-256 değerlerini, motoru, hesaplanan hataları ve uyarı eşleşmelerini denetler. Dosya özeti tek başına veri kaynağını kanıtlamaz.
