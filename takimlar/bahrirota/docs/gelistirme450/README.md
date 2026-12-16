> V3 arşivi. Bu deney 450 saniyelik eski kayda aittir. V4 için [güncel sonuçlara](../../README.md) bakın.

# O1 üzerinde 450 saniyelik test

[olcumler.csv](olcumler.csv), 14 Aralık 2026 günü TSİ 19.11.47 ile 19.19.16 arasında Linux IIO üzerinden aynı HDC2010'dan toplanan 450 sıcaklık ve bağıl nem çiftini içeriyor. Ardışık okuma aralıklarının bir saniyeden en büyük farkı 0,98 ms civarında. Her satırda sıfırdan başlayan saniye indeksi, °C ve bağıl nem (%RH) bulunur. Eğitim ve doğrulamada bu kayıt kullanılmadı. Sonuçlara göre model seçimi tekrarlanmadı.

Başlıksız ham sayım çiftlerinin SHA-256 özeti kartta ve yerelde eşleşti. Her satır iki ondalık tam sayı, arada virgül, sonunda LF olacak biçimde hesaplandı.

```text
934ce5e004b30443c949614455f0a259c94d96d06a8da5a1a08cabae17a784a1
```

Dönüşümde sıcaklık için (ham − 15887,515151) × 2,517700195 / 1000 ve bağıl nem için ham × 1,525878906 / 1000 kullanıldı. Değerler altı ondalığa yuvarlanmıştır.

Model t=9 anında ilk kez son on çifti görür. t anında hesaplanan h saniye ileri tahmin t+h anında karşılaştırılır. Geleceğe uzanan eksik hedefler değerlendirilmez. Kayıt uzunluğu N için hedef sayısı N − 9 − h olur. N=450 için +1, +30 ve +60 saniyede sırasıyla 440, 411, 381 tahmin vardır. Her kanalda mutlak farklar toplanıp hedef sayısına bölünür. Son değeri taşıyan yöntem de aynı anları görür.

Tek bir laboratuvar kartı ve kısa süreli gözlem, farklı sıcaklık rejimleri ve sahadaki ekipman için genelleme sağlamaz. Doğrulanmış arıza etiketi yoktur.
