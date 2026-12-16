"""Compile only with training data. Run from tidl/ in an amd64 Linux container."""
from pathlib import Path
import os, sys, json, hashlib
import onnx, onnxruntime as ort
import numpy as np
team=Path(os.getenv('TEAM','/team'))
sys.path.insert(0,str(team/'src'))
from iklim import csv_oku
from ufuk import hazirla
bits=int(sys.argv[1])
assert bits in (8,16)
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=False)
art=out/'artifacts'
art.mkdir()
model=out/'cnn.onnx'
net=onnx.load(team/'model/cnn.onnx')
from esit import esit
net=esit(net,sys.argv[3] if len(sys.argv)>3 else "original")
onnx.save(onnx.shape_inference.infer_shapes(net),model)
values=csv_oku(team/'training/egitim.csv')
data=[]
for i in range(len(values)-9):
    _,x=hazirla(values[i:i+10])
    data.append(np.array(x,dtype='float32').T.copy().reshape(1,2,1,10))
# Span both positive and negative activations with the largest training responses.
from ufuk import hesap
w=json.loads((team/'model/ufuk.json').read_text())['aglar']['cnn']
def peak(a):
    return max(abs(v) for v in hesap('cnn',w,a.reshape(2,10).T.tolist()))
data=sorted(data,key=peak,reverse=True)[:4]
data=[np.clip(a*1.35,-3.,3.).astype(np.float32) for a in data]
print('train calibration peaks',list(map(peak,data)))
options={'tidl_tools_path':os.environ['TIDL_TOOLS_PATH'],'artifacts_folder':str(art),
         'tensor_bits':bits,'accuracy_level':int(os.getenv('BR_LEVEL','0')),'debug_level':0,
         'advanced_options:calibration_frames':len(data),
         'advanced_options:calibration_iterations':3,
         'advanced_options:c7x_firmware_version':'11_00_00_00'}
(out/'config.json').write_text(json.dumps(options,indent=2))
print(ort.get_available_providers(),options,flush=True)
so=ort.SessionOptions()
so.intra_op_num_threads=1
s=ort.InferenceSession(str(model),sess_options=so,providers=['TIDLCompilationProvider','CPUExecutionProvider'],provider_options=[options,{}])
s.disable_fallback()
print('Compile session',s.get_providers(),flush=True)
for a in data: s.run(None,{'x':a})
del s
assert list(art.glob('*_net.bin')), 'No compiled subgraph'
print('COMPILED',bits,len(data))
