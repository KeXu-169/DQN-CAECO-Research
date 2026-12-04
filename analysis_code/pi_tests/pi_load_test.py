"""A5/B3 tren Raspberry Pi 5: do thoi gian suy luan GRU + DQN khi Edge chiu tai nen (stress-ng).
Dung: python3 pi_load_test.py      (can: sudo apt install stress-ng ; pip install psutil)"""
import json, time, subprocess, statistics as st, numpy as np, onnxruntime as ort, psutil, csv, os
cfg = json.load(open("models/gru_config.json")); mu = np.array(cfg["scaler_mean"], np.float32); sc = np.array(cfg["scaler_scale"], np.float32)
gru = ort.InferenceSession("models/gru_classifier.onnx", providers=["CPUExecutionProvider"])
dqn = ort.InferenceSession("models/dqn_caeco_net.onnx", providers=["CPUExecutionProvider"]); din = dqn.get_inputs()[0].name
X = np.load("test_windows.npy")[:300].astype(np.float32)
def temp():
    try: return int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000
    except Exception: return float("nan")
LEVELS = [("idle", None), ("cpu 50%", "--cpu 2 --cpu-load 100"), ("cpu 100%", "--cpu 4 --cpu-load 100"),
          ("cpu 100% + ram 70%", "--cpu 4 --cpu-load 100 --vm 1 --vm-bytes 70%")]
rows = []
for name, args in LEVELS:
    p = subprocess.Popen(["stress-ng"] + args.split() + ["--timeout", "120s"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if args else None
    time.sleep(8); psutil.cpu_percent(None)
    tg, td = [], []
    for w in X:
        t0 = time.perf_counter(); lg = gru.run(None, {"input": ((w - mu) / sc)[None]})[0]; tg.append((time.perf_counter() - t0) * 1000)
        pr = np.exp(lg - lg.max()); pr /= pr.sum(); s = np.array([[pr.argmax() / 2, float(pr[0, 1] * .5 + pr[0, 2]), 0, .5, .5, 1, 0]], np.float32)
        t0 = time.perf_counter(); dqn.run(None, {din: s}); td.append((time.perf_counter() - t0) * 1000)
    cpu = psutil.cpu_percent(None); ram = psutil.virtual_memory().percent; tc = temp()
    if p: p.terminate(); p.wait()
    q = lambda v, k: float(np.percentile(v, k))
    r = dict(level=name, cpu_pct=cpu, ram_pct=ram, temp_c=tc, gru_med_ms=st.median(tg), gru_p95_ms=q(tg, 95), dqn_med_ms=st.median(td), dqn_p95_ms=q(td, 95),
             cycle_p95_ms=q(np.array(tg) + np.array(td), 95)); rows.append(r)
    print(f"{name:20s} CPU {cpu:5.1f}% RAM {ram:5.1f}% {tc:4.1f}C | GRU {r['gru_med_ms']:.2f}/{r['gru_p95_ms']:.2f} ms | DQN {r['dqn_med_ms']:.3f}/{r['dqn_p95_ms']:.3f} ms (trung vi/p95)", flush=True)
    time.sleep(20)
with open("pi_load_result.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("Da luu pi_load_result.csv")
