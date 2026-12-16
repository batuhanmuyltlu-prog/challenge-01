# Deneyleri yeniden çalıştırma

[Kurulum](../README.md#kurulum-ve-çalıştırma) adımlarından sonra depo kökünde takım klasörüne geçin. Yeni dosyalar için ayrı bir klasör oluşturun. Aşağıdaki komutlar aynı terminalde çalışır.

```bash
cd takimlar/bahrirota
cikti=$(mktemp -d)
echo "$cikti"
```

## 1. V4 ana testini denetleme

```bash
CIKTI_DIZINI="$cikti" bash degerlendir.sh
python3 -B src/izle.py --mod kiyas
python3 -B training/ana_grafik.py > "$cikti/ana-test.svg"
python3 -B src/rapor.py test-seti/olcumler.csv "$cikti/ana-test.html"
```

İlk komut sonuçları `sonuc.json` dosyasına yazar. Üçüncü komut ana sayfadaki grafiği, son komut ise aynı kaydın etkileşimli raporunu üretir. HTML dosyasını indirip tarayıcıda açın. Rapordaki veriler geçmiş kayıttan gelir. [Gerçek sensörle gösterim](README.md) ayrı çalıştırılır.

| Kontrol | Beklenen |
|---|---|
| Ölçüm / tam pencere / +30 sn hedefi | 600 / 591 / 561 |
| Birincil metrik | Sicaklik_MAE_30s_C ≈ 0,03914846 |
| Uyarı / eşleşme / kaçan / yanlış / açık | 5 / 4 / 0 / 0 / 1 |
| Eşleşen uyarıların ortalama ön süresi | 24,25 saniye |

[O1 ölçümüyle](v4-onnx.json) karşılaştırırken cihazın sürelerini kendi bilgisayarınızdan beklemeyin. Alternatif deneyler için [bileşen karşılaştırması](../training/kiyas.py), [zaman aralıkları](../training/incele.py) ve [sistem sayaçları](../training/telemetri.py) betiklerini kullanabilirsiniz.

## 2. İkinci kart ve araştırma sürümleri

```bash
python3 -B training/kart_b_kontrol.py
python3 -B training/v5_kiyas.py > "$cikti/v5.json"
python3 -B training/v6_stres.py > "$cikti/v6.json"
```

- [Kart B](kart-b/README.md) için ham bloklar, kayıt kalitesi, V4 ve aday sonuçları tekrar denetlenir.
- [V5](v5/README.md) üç arşiv kaydıyla karşılaştırılır. B kartının ilk yarısı eğitimde kullanıldığı için karşılaştırma ikinci yarıyla sınırlıdır.
- [V6](v6/README.md) aynı üç kaydı ve sekiz yapay senaryoyu ayrı ayrı raporlar. Yapay serileri gerçek kart ölçümlerine eklemeyin.

## 3. V6 oturum paneli

[Paneli](v6/oturum.html) GitHub üzerinden indirip bilgisayarda açın. Örnek, Kart B’nin 5.001–6.800. ölçümlerinden bilgisayarda oluşturuldu. Yeni bir oturum için [V6 kayıt adımlarını](v6/README.md) izleyin. Kartta tekrar doğrulamasından sonra `olcum.csv` ve `olcum.csv.json` dosyalarını birlikte saklayın. **Kayıt aç** düğmesiyle ikisini aynı anda seçin.

Panel 1.800 örneklik oturum kabul eder. CSV özetini, örnek sırasını, zaman sapmalarını, 30 saniyelik tahminlerin hatalarını ve uyarı eşleşmelerini tarayıcıda kontrol eder. Kayıtları bir sunucuya göndermez. Paneldeki denetim dosyaların tutarlılığını sınar. Kart kaynağını doğrulamak ve çıkarımı yeniden çalıştırmak için terminal kaydını ve karttaki doğrulama sonucunu da koruyun. Bağlantı bilgilerini paylaşmayın.

## 4. Dosya bütünlüğü

Takım klasöründe Linux için aşağıdaki komutları kullanın. macOS’ta `sha256sum` yerine `shasum -a 256` yazın.

```bash
sha256sum -c docs/surum.sha256
sha256sum -c docs/v4-kilit.sha256
sha256sum -c docs/v5/kilit.sha256
sha256sum -c docs/v6/kilit.sha256
```

İlk liste güncel dağıtımı, diğerleri ilgili deneylerde sabitlenen dosyaları kapsar. Eski `docs/kilit.sha256` listesi [V3 arşivine](protokol.md) aittir. Dosya özetleri tek başına bağımsız tarih kanıtı sunmaz.
