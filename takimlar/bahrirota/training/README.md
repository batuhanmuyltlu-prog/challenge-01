# Eğitim ve doğrulama

Python 3.11 ile denendi. Komutları takım dizininde, yeni bir çıktı klasöründe çalıştırın. Model eğitimi ve ONNX denetimi isteğe bağlıdır. Panel ve jüri testi NumPy ve ONNX Runtime gerektirir. O1 üzerinde Edge AI ortamını kullanın. Aşağıdaki eğitim komutları bilgisayar içindir.

```bash
mkdir tekrar
python3 -m venv tekrar/ortam
tekrar/ortam/bin/python -m pip install numpy==1.26.4 onnx==1.17.0 onnxruntime==1.21.0
python3 training/dongu_egit.py tekrar/dongu.json
tekrar/ortam/bin/python training/evre_egit.py tekrar/evre.json
tekrar/ortam/bin/python training/egit.py training/egitim.csv tekrar/iklim.json
tekrar/ortam/bin/python training/uzun_egit.py tekrar/ufuk.json
tekrar/ortam/bin/python training/onnx_kontrol.py tekrar/cnn.onnx
tekrar/ortam/bin/python -B -m unittest discover -s training -v
```

ONNX betiği paketteki ufuk.json dosyasını okur. Kayıtların herhangi birine yeni baştan uyum sağlamaz. Üretilen CNN dalı, merkezleme ve ölçekleme sonrasındaki girdiyi alır. NCHW şekli 1 × 2 × 1 × 10, çıktı sırası +30 °C, +30 nem, +60 °C, +60 nem için **normalize farklardır**. Isı ve nem girişinde sırasıyla 0,05 ve 0,08 ölçeği kullanılır. Fiziksel değere dönmek için çıktı ilgili ölçekle çarpılır ve son beş örneğin medyanına eklenir. Canlı birleşik modelde yalnızca seçilen CNN çıkışları kullanılır. Eşdeğer matris gösteriminin [TIDL ölçümleri](../docs/tidl.md) ayrı bir deneyde alındı.

## Kayıtların rolleri

1. 14 Aralık 2026 tarihli 240 ölçümün ilk 160 satırı egitim.csv dosyasındadır. İlk sürümdeki 80 satırlık test, docs/ilk80 klasöründe saklandı. Bu 80 satır yeni modelin eğitimine ve seçimine girmedi.
2. Aynı gün ayrı bir 120 saniyelik kayıt, dogrulama.csv dosyasında yer alır. Önceki sürümde kontrol amaçlı kullanılmıştı. Bu sürümde model seçimine girdiği için nihai test olarak kullanılmaz.
3. 420 satırlık eski test bu sürümde kalibrasyon420.csv adıyla öğrenme verisine taşındı.
4. V4 için 450 ve 180 satır geliştirme kontrolüdür. Komşu örnekleri yalnız ilk 160, ayrı 120 ve 420 satırdan üretilir. 600 satırlık test-seti/olcumler.csv yeni V4 ana testidir. [V4 yöntemi](../docs/yontem.md). Kayıtlar arası zaman boşluklarını aşan pencere oluşturulmaz.

## V3 ve öncesindeki temel modellerin öğrenimi

V3 çevrim öğrenimi ve V2 modelinden gelen tahminlerin nasıl kullanıldığı [deney protokolünde](../docs/protokol.md) anlatılır. Aşağıda temel modeller açıklanmıştır.

Bir saniyelik Ridge son 10 gözlemin fark özelliklerini kullanır. İlk 120 satırdaki 110 pencerede tahmin edilen değişime uydurulur. Sabit terim hariç L2 cezası 5'tir. Son 40 satırda her kanalın mutlak hatasının %97,5 yüzdeliği hesaplanır. Eşik alt sınırları 0,01 °C ve 0,02 nem puanıdır.

30 ve 60 saniyelik modeller sırasıyla 121 ve 91 örtüşen pencereyle eğitilir. Her pencerede iki kanal kendi son beş örneğinin medyanına göre merkezlenip ölçeklendirilir ve [-3, 3] aralığına kırpılır. Her süre için ayrı katsayılar öğrenilir. Ortak çıkarım için aynı mimarinin iki ağı bloklar halinde birleştirilir. NumPy ile eğitim sırasındaki tahminlerle standart Python çıktıları karşılaştırılır.

- Ridge, 20 girdili doğrusal regresyon ve 40 L2 cezası kullanır.
- CNN, süre başına altı filtre, üç adımlık çekirdek, ReLU, global ortalama ve iki doğrusal çıktı içerir.
- LSTM, süre başına altı gizli birim, 10 zaman adımı ve iki doğrusal çıkış kullanır. Gizli durum her pencerede sıfırlanır.
- İki sinir ağı için sabit tohum 81, 45 tam küme adımı, Adam öğrenme hızı 0,008 ve pseudo-Huber kaybı kullanılır.

Her süre ve kanal için doğrulama MAE'si en düşük öğrenilmiş model seçilir. Son gözlem ve son beş ölçümün medyanı ayrıca kıyaslanır. Doğrulamada +30 için 81, +60 için 51 hedef vardır. Ardışık pencereler bağımsız deneyler sayılmaz.

## Yeni ölçüm

```bash
python3 src/izle.py --adet 900 --kayit oturum03.csv
```

Mevcut kayıtların üzerine yazılmaz. Yeni bir kaydı sınamak için ayrı bir klasörde olcumler.csv adıyla saklayıp --test-seti ile o klasörü seçin. Ek sistem sütunları regresyona girdi olmaz. ayir.py yalnızca ilk ham oturumdaki 240 sayım çifti ve o O1'in IIO ölçekleri içindir.

## Çalışma modelini üretme

Önceki dışa aktarma betiği ilk CNN grafiğini üretir. Aşağıdaki komut aynı ağırlıklardan iki motorda kullanılan eşdeğer grafiği çıkarır. Proje klasöründe çalıştırın.

```bash
tekrar/ortam/bin/python -c 'import sys,onnx; sys.path.insert(0,"training"); from esit import esit; onnx.save(onnx.shape_inference.infer_shapes(esit(onnx.load("tekrar/cnn.onnx"),"dense")),"tekrar/cnn-dense.onnx")'
```

16 bit dosyalar model/tidl16 klasöründe hazırdır. Yeniden derleme için TI araçlarının 11_00_06_00 sürümü, AM67A hedefi, C7x firmware 11_00_00_00 ve TI ONNX Runtime içeren x86-64 Linux ortamında `TEAM="$PWD" python3 training/derle.py 16 tekrar/dense16 dense` çalıştırın. Derleyici TIDL_TOOLS_PATH ortam değişkenini kullanır. Kalibrasyon yalnız egitim.csv üzerinden yapılır. Ağırlık değişirse ONNX ve TIDL dosyalarını birlikte yenileyip eşliği doğrulayın. Model özetleri model/motor.sha256 içindedir.
