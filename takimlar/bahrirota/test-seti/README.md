# O1 üzerinde 600 saniyelik ana test

14 Aralık 2026 günü uzaktan kullanılan tek T3 Gemstone O1 kartının HDC2010 sensöründen 1 Hz hedefiyle alınan [600 ardışık ölçüm](olcumler.csv). Ölçüm sırasında kartta V3 çalıştı. V4 modeli ve karar kodu kayıt bitmeden, ilk satır ve kayıt durumu teknik olarak kontrol edildikten sonra [yerel dosya özetleriyle](../docs/v4-kilit.sha256) sabitlendi. Test dizisi bu aşamadan sonra aktarıldı. Liste haricî zaman damgası sağlamaz. Yeni model bu oturumda eğitilmedi. V4'ün canlı çalışması ayrı bir kayıtta sınandı.

Sütunlar sırasıyla sıfırdan başlayan zaman adımı (s), sıcaklık (°C), bağıl nem (%RH), Linux'ta okunan en yüksek termal bölge değeri (°C) ve CPU yüküdür (%). İlk CPU ölçümünde önceki sayaç değeri olmadığı için hücre boştur. CPU iki ondalığa yuvarlanır. Model sadece sıcaklık ve nemi kullanır. Hedef veya V3 tahminleri dosyada yoktur. Kaydın Linux IIO okuyucusu yarım saniyeyi aşan gecikmede çalışmayı keser. Tam zaman damgası ayrıca tutulmadı.

Karttaki ve yereldeki CSV için SHA-256 değeri `ceea48faad34c89d5eda61fb930eb592db3c4886e4b35acb1abfd9bc39df40b5`. Satırlar LF ile biter. İlk tahmin 9. saniyede yapılır. Hedef anı kaydı aşarsa hata hesabına alınmaz. Bir, otuz ve altmış saniye için sırasıyla 590, 561 ve 531 hedef vardır. Pencereler örtüşür. Gözlemler tek kart ve tek güne aittir. [Kapsam ve olay sayımı](../docs/yontem.md).
