# Veri akışı

- **demo.py** canlı akışta bir tahmini ekranda 30 saniye sabit tutar ve hedef anındaki gerçek ölçümle karşılaştırır.
- **izle.py** canlı terminal, kayıt oynatma, test ve modelleri karşılaştırma için tek giriş noktasıdır. Linux IIO içinden adı hdc2010 olan aygıtı bulur. Her okuma için sıcaklık ve bağıl nemi alır. Canlı ölçüm yapılamıyorsa sentetik değere geçmeden hata verir.
- **iklim.py** sensör kodu, CSV denetimi, önceki sürümün bir saniyelik Ridge tahmini ve sapma oranını içerir. Eski deneyin tek başına testi docs/ilk80 dosyasını kullanır.
- **evre.py** V4 için olay zamanını ve 30 saniyelik örüntüyü kullanarak sıcaklık tahmini, uyarı ve model uyumsuzluğu üretir. [V4 algoritması](../docs/yontem.md).
- **dongu.py** V3 için son 122 gözlemden çevrim konumunu tahmin eder. Uyum skoru, oylar ve son artışa göre ön uyarı üretir. [Deney protokolü](../docs/protokol.md).
- **motor.py** CNN oturumunu bir kez açar. ONNX CPU varsayılandır. TIDL 16 bit için her çağrıda alt grafik işleme süresinin pozitif olduğunu kontrol eder.
- **ufuk.py** 30 ve 60 saniyelik tahminlerde CNN, Ridge ve LSTM çıktılarını seçer. Son 10 gözlemden hareket eder. Önceki bir tahmini yeni ölçüm olarak kullanmaz.
- **rapor.py** ve **panel.html** kayıtlı ölçümlerden tek dosyalık etkileşimli rapor üretir. Son 120 saniyeyi gösterir. Gelecek tahmini sağda, daha önce yapılmış tahmin grafikte ölçümle aynı saniyede görünür. Hata tablosu seçilen ana kadar tamamlanmış tüm tahminleri kapsar.

Sistem bilgileri Linux thermal_zone sensörlerinin en yüksek sıcaklığı, /proc/stat sayaç farkından CPU kullanımı ve /proc/meminfo üzerinden 1 − MemAvailable / MemTotal oranıdır. CPU ilk saniyede henüz oluşmaz. Erişilemeyen ölçümler çizgiyle gösterilir. CSV günlüğünde sistem ölçümleri yanında ön uyarı, artış bayrağı, 30 saniyelik tahminler, uyum ve oy sayısı da yer alır. Bu üç sistem değeri operatör içindir ve modelin girişine katılmaz. Tekrar modunda yerel bilgisayarın sistem değerleri kullanılmaz.

Canlı grafikte çizgiler kendi son 60 örneğinin minimum ve maksimumuna göre ölçeklenir. Göreli hareketi gösterir. Renkli ekran için en az 80 sütun ve 24 satır önerilir. Çıktı bir dosyaya yönlendirilirse renk kodları yerine her saniye bir JSON satırı yazılır. Ölçümler yarım saniyeden fazla gecikirse akış durur.

## Araştırma kodu

- [v5.py](v5.py), V4 tahminini son artıştan geçen süreyle düzeltir. Üç arşiv oturumuna ait karşılaştırmalar [V5 deneyinde](../docs/v5/README.md) yer alır.
- [v6.py](v6.py), bir sensör okumasıyla V4, V5, V6 ve zamanlayıcıları karşılaştırır. [V6 oturum paneli](../docs/v6/oturum.html) kayıt dosyalarını incelemek için kullanılır. [Tekrarlama adımları](../docs/tekrar.md)
