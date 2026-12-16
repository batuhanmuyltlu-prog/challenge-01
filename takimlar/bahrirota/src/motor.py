"""CNN için tek oturum. TIDL istendiğinde sessiz CPU geçişine izin verme."""
import hashlib
import math
import os
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
MOTORLAR = ('onnx', 'tidl16')
CPU = 'CPUExecutionProvider'
TIDL = 'TIDLExecutionProvider'


def dosyalari_dogrula(kok, tidl):
    gereken = {'model/cnn-dense.onnx'}
    if tidl:
        gereken.update('model/tidl16/' + ad for ad in (
            'subgraph_0_tidl_net.bin', 'subgraph_0_tidl_io_1.bin',
            'onnxrtMetaData.txt', 'allowedNode.txt'))
    for satir in (kok/'model/motor.sha256').read_text().splitlines():
        ozet, ad = satir.split(maxsplit=1)
        if ad in gereken:
            if hashlib.sha256((kok/ad).read_bytes()).hexdigest() != ozet:
                raise RuntimeError(f'Model bütünlük hatası ({ad})')
            gereken.remove(ad)
    if gereken:
        raise RuntimeError('Model özetleri eksik')


def yerel_gunlugu_ayir():
    # TIDL C kitaplığı stdout'a yazar. Python JSON çıktısını ayrı tut.
    sys.stdout.flush()
    asil = os.dup(1)
    os.dup2(2, 1)
    sys.stdout = os.fdopen(asil, 'w', encoding='utf-8', buffering=1)


class Cnn:
    def __init__(self, motor='onnx'):
        if motor not in MOTORLAR:
            raise ValueError('Bilinmeyen CNN motoru')
        self.motor = motor
        self.tidl = motor == 'tidl16'
        self.etiket = 'TIDL 16 bit' if self.tidl else 'ONNX CPU'
        self.sayac = 0
        try:
            import numpy as np
            import onnxruntime as ort
        except ImportError as exc:
            raise RuntimeError('NumPy ve ONNX Runtime gerekli. O1 için Edge AI ortamını açın.') from exc
        self.np = np
        saglayicilar, ayarlar = [CPU], [{}]
        if self.tidl:
            if TIDL not in ort.get_available_providers():
                raise RuntimeError('TIDLExecutionProvider yok. O1 Edge AI ortamını kontrol edin.')
            if os.geteuid() != 0:
                raise RuntimeError('TIDL 16 bit için O1 üzerinde root yetkisi gerekiyor.')
            saglayicilar.insert(0, TIDL)
            ayarlar.insert(0, {'artifacts_folder': str(KOK/'model/tidl16'), 'debug_level': 0})
        dosyalari_dogrula(KOK, self.tidl)
        opt = ort.SessionOptions()
        opt.intra_op_num_threads = opt.inter_op_num_threads = 1
        self.oturum = ort.InferenceSession(str(KOK/'model/cnn-dense.onnx'),
            sess_options=opt, providers=saglayicilar, provider_options=ayarlar)
        self.oturum.disable_fallback()
        if self.oturum.get_providers()[:1] != saglayicilar[:1]:
            raise RuntimeError(f'{self.etiket} oturumu açılamadı')
        if self.tidl and not hasattr(self.oturum, 'get_TI_benchmark_data'):
            raise RuntimeError('TI işlem sayaçları bulunamadı')

    def __call__(self, x):
        a = self.np.ascontiguousarray(self.np.asarray(x, dtype=self.np.float32).T).reshape(1,2,1,10)
        y = self.oturum.run(None, {'x': a})[0]
        if self.tidl:
            d = self.oturum.get_TI_benchmark_data()
            son = [k for k in d if 'subgraph_' in k and k.endswith('_proc_end')]
            if len(son) != 1 or d[son[0]] <= d.get(son[0][:-3]+'start', math.inf):
                raise RuntimeError('C7x üzerinde TIDL çıkarımı doğrulanamadı')
        if y.shape != (1,4) or not self.np.isfinite(y).all():
            raise RuntimeError('Geçersiz CNN çıktısı')
        self.sayac += 1
        return y[0].tolist()
