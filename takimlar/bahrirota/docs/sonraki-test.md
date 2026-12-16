# Ek O1 oturumları için deney planı

Amacımız, yeni günlerde ve kartlarda sonuçların korunup korunmadığını incelemek. Hedef, birden fazla günde en az üç oturumda 3.600'er ayrı ölçüm. Bunlar henüz toplanmış veriler değildir.

1. Karşılaştırılacak sürümü ve ölçütü sabitleyin. Takım dizininde `sha256sum -c docs/v4-kilit.sha256` ile kontrol edin. Yeni kayıtları gördükten sonra ayar değişirse onları geliştirme kayıtlarına alın ve yeni test ayırın.
2. Ayrı gün ve mümkünse farklı O1 kartı seçin. İzin verilen normal çalışma koşullarını kullanın. Kartları anonim A, B gibi kodlayın. Ortam ve iş yükünü not edin. Donanım yapılandırmasını değiştirmeyin. Randevunun bitimine yeterli süre bırakın.
3. O1'de takım dizininde bir kayıt başlatın. Her seferinde yeni dosya adı kullanın.

```bash
source /opt/t3-edgeai-env
mkdir -p ~/bahrirota-kayit
python3 -B src/izle.py --adet 3600 --kayit ~/bahrirota-kayit/A-gun1.csv
```

4. Dosyaları oturum bitmeden saklayın. Her dosyanın 3.600 satır ve başlık içerdiğini kontrol edin. Kesilen oturumu ayrıca raporlayın. Satırları çoğaltmayın ve boşlukları doldurmayın. Ham veriyi anonimleştirip özetini alın.
5. Aynı sürümde bütün yeni oturumları sıfır geçmişle sınayın.

```bash
python3 -B training/oturumlar.py ~/bahrirota-kayit/*.csv
```

Araç aynı içeriğin iki kez sayılmasını ve bilinen tam kayıtların tekrarını reddeder. Kısmi örtüşme veya farklı kart kimliğini otomatik doğrulamaz. Ana hata, hedef sayısıyla ağırlıklandırılmış mutlak hatadır. Her kartın kendi sonuçlarını da bildirin. Sürekli aynı performansı gösterdiği ancak farklı ortamlarda tekrarlanırsa ileri sürülebilir. Erken uyarıda kaçan olaylar ve karşılıksız uyarılar da önemlidir.
