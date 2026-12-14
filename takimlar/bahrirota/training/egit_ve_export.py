import csv, json, math, os, random, struct

random.seed(42)

def ornek_uret(sinif):
    if sinif == 0:  # Normal calisma
        return [
            random.gauss(0.02, 0.04), random.gauss(-0.01, 0.04), random.gauss(9.81, 0.06),
            random.gauss(0.1, 0.3), random.gauss(-0.1, 0.3), random.gauss(0.0, 0.3),
            random.gauss(38.0, 2.5), random.gauss(42.0, 4.0)
        ]
    elif sinif == 1:  # Mekanik titresim anomalisi
        return [
            random.gauss(1.6, 0.45), random.gauss(-1.4, 0.45), random.gauss(11.4, 0.6),
            random.gauss(18.0, 5.0), random.gauss(-16.0, 5.0), random.gauss(14.0, 4.5),
            random.gauss(43.0, 3.0), random.gauss(40.0, 4.0)
        ]
    else:  # Termal / darbe anomalisi
        return [
            random.gauss(-2.4, 0.6), random.gauss(2.2, 0.6), random.gauss(6.5, 0.8),
            random.gauss(-32.0, 7.0), random.gauss(29.0, 7.0), random.gauss(-25.0, 6.0),
            random.gauss(64.0, 4.0), random.gauss(28.0, 4.0)
        ]

OLCEK = [3.0, 3.0, 12.0, 40.0, 40.0, 35.0, 75.0, 100.0]
def normalize(x):
    return [x[i] / OLCEK[i] for i in range(8)]

# 2 katmanli MLP (8 -> 16 -> 3) egitimi
W1 = [[random.uniform(-0.3, 0.3) for _ in range(16)] for _ in range(8)]
b1 = [0.0] * 16
W2 = [[random.uniform(-0.3, 0.3) for _ in range(3)] for _ in range(16)]
b2 = [0.0] * 3

egitim = [(normalize(ornek_uret(s)), s) for s in [0, 1, 2] for _ in range(300)]
lr = 0.08
for _ in range(35):
    random.shuffle(egitim)
    for x, y in egitim:
        h_lin = [sum(x[i] * W1[i][j] for i in range(8)) + b1[j] for j in range(16)]
        h = [v if v > 0.0 else 0.0 for v in h_lin]
        logits = [sum(h[j] * W2[j][k] for j in range(16)) + b2[k] for k in range(3)]
        m = max(logits)
        exps = [math.exp(v - m) for v in logits]
        s_exp = sum(exps)
        probs = [e / s_exp for e in exps]
        d_out = [probs[k] - (1.0 if k == y else 0.0) for k in range(3)]
        d_h = [sum(d_out[k] * W2[j][k] for k in range(3)) if h_lin[j] > 0.0 else 0.0 for j in range(16)]
        for j in range(16):
            for k in range(3):
                W2[j][k] -= lr * h[j] * d_out[k]
        for k in range(3):
            b2[k] -= lr * d_out[k]
        for i in range(8):
            for j in range(16):
                W1[i][j] -= lr * x[i] * d_h[j]
        for j in range(16):
            b1[j] -= lr * d_h[j]

# Saf Python ile Opset-13 ONNX Protobuf yazimi
def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)

def f_varint(fn, val):
    return varint((fn << 3) | 0) + varint(val)

def f_bytes(fn, data):
    return varint((fn << 3) | 2) + varint(len(data)) + data

def tensor_proto(name, dims, vals):
    raw = struct.pack("<" + "f" * len(vals), *vals)
    body = b"".join(f_varint(1, d) for d in dims) + f_varint(2, 1) + f_bytes(8, name.encode()) + f_bytes(9, raw)
    return body

def value_info(name, dims):
    shape = b"".join(f_bytes(1, f_varint(1, d)) for d in dims)
    tt = f_varint(1, 1) + f_bytes(2, shape)
    return f_bytes(1, name.encode()) + f_bytes(2, f_bytes(1, tt))

def node_proto(op, inputs, outputs, name):
    return (
        b"".join(f_bytes(1, i.encode()) for i in inputs)
        + b"".join(f_bytes(2, o.encode()) for o in outputs)
        + f_bytes(3, name.encode())
        + f_bytes(4, op.encode())
    )

w1_flat = [W1[i][j] for i in range(8) for j in range(16)]
w2_flat = [W2[j][k] for j in range(16) for k in range(3)]
inits = [
    tensor_proto("W1", [8, 16], w1_flat),
    tensor_proto("b1", [16], b1),
    tensor_proto("W2", [16, 3], w2_flat),
    tensor_proto("b2", [3], b2),
]
nodes = [
    node_proto("Gemm", ["girdi", "W1", "b1"], ["h1_lin"], "katman1_gemm"),
    node_proto("Relu", ["h1_lin"], ["h1"], "katman1_relu"),
    node_proto("Gemm", ["h1", "W2", "b2"], ["cikti"], "katman2_gemm"),
]
graph = (
    b"".join(f_bytes(1, n) for n in nodes)
    + f_bytes(2, b"bahrirota_imu_anomali")
    + b"".join(f_bytes(5, t) for t in inits)
    + f_bytes(11, value_info("girdi", [1, 8]))
    + f_bytes(12, value_info("cikti", [1, 3]))
)
opset = f_bytes(1, b"") + f_varint(2, 13)
model = f_varint(1, 8) + f_bytes(2, b"bahrirota-edgeai") + f_bytes(7, graph) + f_bytes(8, opset)

os.makedirs("takimlar/bahrirota/model", exist_ok=True)
os.makedirs("takimlar/bahrirota/test-seti", exist_ok=True)
with open("takimlar/bahrirota/model/imu_anomali.onnx", "wb") as f:
    f.write(model)

# 300 orneklik etiketli test-seti uretimi
with open("takimlar/bahrirota/test-seti/imu_test.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ax", "ay", "az", "gx", "gy", "gz", "sicaklik_c", "nem_yuzde", "etiket"])
    for s in [0, 1, 2]:
        for _ in range(100):
            v = ornek_uret(s)
            w.writerow([round(x, 4) for x in v] + [s])

print("Model ve test-seti basariyla uretildi.")
