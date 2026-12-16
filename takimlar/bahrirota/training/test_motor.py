"""Çalışma motorunun sayısal ve donanımsal kontrolleri."""
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
import numpy as np
import onnxruntime as ort
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from motor import Cnn, KOK, CPU, TIDL, dosyalari_dogrula
from izle import csv_oku, modeller, Takip, degerlendir
from ufuk import hazirla, hesap


class MotorTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ag = modeller()
        cls.v = csv_oku(KOK/'training/dogrulama.csv')

    def test_cpu(self):
        c = Cnn()
        self.assertEqual(c.oturum.get_providers(), [CPU])
        w = self.ag[1]['aglar']['cnn']
        for i in range(len(self.v)-9):
            _, x = hazirla(self.v[i:i+10])
            np.testing.assert_allclose(c(x), hesap('cnn', w, x), rtol=0, atol=1e-5)
        self.assertEqual(c.sayac, 111)

    def test_arti_eksik(self):
        dosyalari_dogrula(KOK, True)
        with patch.object(ort,'get_available_providers',return_value=[CPU]):
            with self.assertRaisesRegex(RuntimeError,'TIDLExecutionProvider'):
                Cnn('tidl16')

    def test_sessiz_gecis_yok(self):
        with patch.object(ort,'get_available_providers',return_value=[TIDL,CPU]), \
             patch.object(os,'geteuid',return_value=0), patch.object(ort,'InferenceSession') as s:
            s.return_value.get_providers.return_value=[CPU]
            with self.assertRaisesRegex(RuntimeError,'oturumu'):
                Cnn('tidl16')

    def test_sayac(self):
        with patch.object(ort,'get_available_providers',return_value=[TIDL,CPU]), \
             patch.object(os,'geteuid',return_value=0), patch.object(ort,'InferenceSession') as s:
            a=s.return_value
            a.get_providers.return_value=[TIDL,CPU]
            a.run.return_value=[np.ones((1,4))]
            c=Cnn('tidl16')
            _,x=hazirla(self.v[:10])
            for d in ({},{'ts:subgraph_0_proc_start':4,'ts:subgraph_0_proc_end':4}):
                a.get_TI_benchmark_data.return_value=d
                with self.assertRaisesRegex(RuntimeError,'C7x'):
                    c(x)
            a.get_TI_benchmark_data.return_value={'ts:subgraph_0_proc_start':4,'ts:subgraph_0_proc_end':9}
            self.assertEqual(c(x),[1.]*4)
            self.assertEqual(c.sayac,1)

    def test_canli_ve_test(self):
        t=Takip(self.ag)
        for row in self.v[:9]:
            self.assertIsNone(t.ekle(row)['tahmin'])
        self.assertEqual(t.cnn.sayac,0)
        t.ekle(self.v[9])
        self.assertEqual(t.cnn.sayac,1)
        e=degerlendir(self.ag,self.v,t.cnn)['ek_metrikler']
        self.assertEqual((e['cnn_pencere'],e['cnn_tidl16']),(111,0))

    def test_gunluk_ayrimi(self):
        s=subprocess.run([sys.executable,'-B','-c',
            'from motor import yerel_gunlugu_ayir; import os; yerel_gunlugu_ayir(); os.write(1,b"TI"); print("OK")'],
            cwd=KOK/'src',capture_output=True,check=True,text=True)
        self.assertEqual((s.stdout.strip(),s.stderr.strip()),('OK','TI'))
