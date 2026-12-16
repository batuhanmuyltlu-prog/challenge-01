# İkinci kayıt • V4 çalışırken

[300 ölçüm](olcumler.csv) ana kaydın hemen ardından aynı karttan alındı. Oturum başlangıcında geçmiş sıfırlandı. O1'de ONNX CPU ile 1 Hz hedefli canlı çalışma kullanıldı. Oturumun bir bölümünde aynı kart üzerinde referans ölçüm betiği de çalıştı. İş yükleri kontrollü veya rastgele atanmadı.

Bu kayıtta 70 ve 219. saniyelerde uyarı verildi. 121 ve 242. saniyelerde hızlı artış görüldü. 70. saniyedeki uyarı, ilk artıştan 51 saniye önce olduğu için 30 saniyelik eşleştirme penceresinin dışında kalır. Dolayısıyla hem bir kaçırılan olay hem bir karşılıksız uyarı var. İkinci uyarı 23 saniye önce eşleşti.

Canlı günlükteki yuvarlanmamış tahminlerle altı ondalıklı ölçümler arasındaki +30 sn sıcaklık MAE değeri 0,04508478 °C idi. Altı ondalık basamakla kaydedilen CSV'den yeniden hesaplandığında 0,04509180 °C oldu. Yakın komşular arasındaki sıralama küçük yuvarlama farklarına duyarlı olabilir. Olay zamanları aynı kaldı. Özet tabloda tekrar üretilebilen CSV sonucu kullanıldı.

CSV SHA-256 değeri kartta ve yerelde `104ec166bbd7e66cfe86d7b356a4781bb0e973e358b13633309a92b967e7856f`. [Aynı veri biçimi](../../test-seti/README.md).
