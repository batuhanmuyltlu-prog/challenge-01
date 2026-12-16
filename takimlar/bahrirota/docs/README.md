# Canlı gösterim ve prova

O1 terminalinde en az 80 × 24 karakterlik bir görünüm kullanın. Görüntüye alınacak alanı baştan seçin. Kullanıcı adı, ağ adresi, oturum bilgileri, kişisel bildirimler ve yüzler görünmesin. [T3'ün uzaktan demo yanıtı](https://community.t3gemstone.org/t/demo-videosu-hakkinda-sorum/1058) ve son duyuruları kontrol edin.

Takım klasöründe gerçek sensörle çalışan sunum panelini başlatın.

```bash
source /opt/t3-edgeai-env
python3 -B src/demo.py
```

Panel kartın adını Linux aygıt ağacından okur. Varsayılan ONNX CPU motorunu ve canlı uygulamanın tahmin kodunu kullanır. İlk 10 ölçümden sonra bir tahmin sabitlenir. 30 saniye sonra aynı hedef anındaki HDC2010 ölçümüyle mutlak fark gösterilir. Enter yeni bir tahmin sabitler. Sabitlenen tahmin 90 saniyede bir yenilenir. Q ve Enter ile uygulama durur. Bir oturum en çok 20 dakika sürer.

Görüntüde saat ve sensörden okunan değerler ilerlemelidir. Her yeni çekimde o kayıttaki sayılara göre [konuşma metnini](anlatim.md) güncelleyin. HTML oynatıcı veya test dosyası canlı görüntü amacıyla kullanılmaz.

Önceki ayrıntılı terminal paneli de kullanılabilir.

```bash
python3 src/izle.py --adet 300
```

Çekim sırasında gerçekleşmeyen bir olayı gerçekleşmiş gibi anlatmayın. O an ekrandaki değeri ve ne anlama geldiğini açıklayın. Videoyu liste dışı ya da herkese açık olarak YouTube'a yükleyip bağlantıyı takım README'sine ve başvuruya ekleyin.

[İlk sürüm grafiği](test.svg) ile [eski 80 ölçüm](ilk80/olcumler.csv) arşiv amaçlıdır.
