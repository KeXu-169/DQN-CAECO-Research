# export_dqn_header.py - xuat trong so DQN-CAECO co xet mang (ONNX) ra file C header cho ESP32-S3
# BAN DA SUA (30/11): doc theo TEN initializer thay vi vi tri co dinh, vi ban ONNX xuat lai
# (tu dqn_net_seed0.zip hien tai, dung opset 18/onnx moi) co thu tu initializer khac ban cu,
# tuy ten (q_net.0/2/4.weight/bias) khong doi.
# Dung: python export_dqn_header.py [models/dqn_caeco_net_seed0_fixed.onnx]
import sys, onnx, numpy as np, onnxruntime as ort
from onnx import numpy_helper
path = sys.argv[1] if len(sys.argv) > 1 else "models/dqn_caeco_net_seed0_fixed.onnx"
m = onnx.load(path)
by_name = {i.name: numpy_helper.to_array(i) for i in m.graph.initializer}
names = ["q_net.0.weight", "q_net.0.bias", "q_net.2.weight", "q_net.2.bias", "q_net.4.weight", "q_net.4.bias"]
P = [by_name[n] for n in names]
assert [p.shape for p in P] == [(128, 7), (128,), (128, 128), (128,), (4, 128), (4,)], [p.shape for p in P]
def arr(name, a): return f"const float {name}[{a.size}] = {{{', '.join(f'{v:.8e}f' for v in a.flatten())}}};\n"
with open("edge_ai_esp32/dqn_weights.h", "w") as f:
    f.write(f"// Tu dong sinh tu {path}: 7 -> 128 -> 128 -> 4 (ReLU)\n#pragma once\n")
    for n, a in zip(["DQN_W1", "DQN_B1", "DQN_W2", "DQN_B2", "DQN_W3", "DQN_B3"], P): f.write(arr(n, a))
s = ort.InferenceSession(path, providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name
X = np.random.default_rng(0).random((5000, 7)).astype(np.float32)
def fwd(x):
    h = np.maximum(P[0] @ x + P[1], 0); h = np.maximum(P[2] @ h + P[3], 0); return P[4] @ h + P[5]
same = sum(int(np.argmax(fwd(x))) == int(np.argmax(s.run(None, {n: x[None]})[0])) for x in X)
print(f"Da ghi edge_ai_esp32/dqn_weights.h | tinh tay (giong code C) trung voi ONNX: {same}/5000")
