> V3 arşivi. Bu deney 450 saniyelik eski kayda aittir. V4 için [güncel sonuçlara](../README.md) bakın.

# O1 motor provası • 14 Aralık 2026

**ONNX CPU varsayılan, TIDL 16 bit isteğe bağlıdır.** İki motor da aynı CNN ağırlıklarını ve giriş düzenini kullanır. TIDL kipinde yalnız CNN dalı C7x'e gider. LSTM, Ridge, çevrim eşleme ve uyarı hesabı CPU'da kalır.

| Ağ yalıtımlı prova | ONNX CPU | TIDL 16 bit |
|---|---:|---:|
| Tam pencere | 441 | 441 |
| +30 sn hedef sayısı | 411 | 411 |
| +30 sn sıcaklık MAE (°C) | 0,03784909 | 0,03784909 |
| +30 sn nem MAE (puan) | 0,03581655 | 0,03581650 |
| +60 sn nem MAE (puan) | 0,03510504 | 0,03510512 |
| Pencere başına ortalama (ms) | 24,304 | 25,639 |
| P95 (ms) | 26,208 | 27,545 |

Süreler tüm tahmin döngüsünü kapsar. Oturum kurulumu, sensör beklemesi ve çizim hariçtir. [Önceki tek CNN deneyinin](tidl.md) süreleri yalnız ağ çağrısını kapsıyordu. Bu kartta ONNX CPU daha kısa sürdü. Sıcaklık dalları ortak olduğundan sıcaklık hatası aynı kaldı.

Yerel provada yarışmanın [ölçüm betiği](../../../olcum/calistir.py) O1 üzerinde her motor için ayrı çalışma kopyası oluşturdu. Varsayılan ağ yalıtımı etkin kaldı. Betiğin SHA-256 özeti `9c684f1112814cc3d0c4bccac281e410fb0a7d9b562ca89dfba9fb6ebfd8ec42`. Çalıştırma günlüklerinde iki kez `unshare --net` doğrulandı. [Prova özeti](o1-prova.txt) resmî jüri puanı değildir.

[ONNX CPU](o1-onnx.json) ve [TIDL 16 bit](o1-tidl16.json) doğrudan takım betiğiyle ölçüldü. Doğrudan ve yalıtımlı çalışmaların 37 ek metriği her motor için birebir eşleşti. Süreler çalıştırmalar arasında değişir. TIDL'de dört düğüm tek alt grafikte işlendi. 441 pencerenin her birinde pozitif işlem süresi kontrol edildi. Canlı HDC2010 testinde motor başına 12 okuma yapıldı. İlk 9 okuma sonrasında üçer geçerli tahmin alındı.

## Tekrar çalıştırma

Referans O1'de repo kökünden motor başına bir komut çalıştırın.

```bash
sudo python3 olcum/calistir.py --takim bahrirota
sudo env BAHRIROTA_MOTOR=tidl16 python3 olcum/calistir.py --takim bahrirota
```

Terminal panelindeki motor adı seçimi gösterir. Sonuç JSON'unda `cnn_tidl16` ONNX CPU için 0, TIDL 16 bit için 1 olur. `cnn_pencere` başarılı CNN çağrılarını sayar.
