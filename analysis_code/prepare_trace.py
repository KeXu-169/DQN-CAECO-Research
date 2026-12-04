"""A1 - Tao chuoi trang thai theo thoi gian tu 53179 ban ghi that (buoc 10 phut, cua so 15 mau nhu Edge)."""
import json, numpy as np, pandas as pd, onnxruntime as ort
SRC = "/mnt/user-data/uploads/dataset_6-7_2026_-_Copy.csv"
lab = json.load(open("models/labeling_config.json")); g = json.load(open("models/gru_config.json"))
d = pd.read_csv(SRC, parse_dates=["Timestamp"]).sort_values("Timestamp")
d = d[(d["pH"] >= 3.5) & (d["SoilHumidity(%)"] >= 5)].reset_index(drop=True)
assert len(d) == 53179, len(d)
cm = lab["column_map"]; hs = np.zeros(len(d))
for k, t in lab["thresholds"].items():
    v = d[cm[k]].values; lo, hi = t["optimal"]
    sc = np.where((v >= lo) & (v <= hi), 0, np.where(((v >= t["warn_low"]) & (v < lo)) | ((v > hi) & (v <= t["warn_high"])), 1, 2))
    d[f"{k}_Score"] = sc; hs += lab["weights"][k] * sc
d["HealthScore"] = hs
d["label"] = np.where(hs <= 2, 0, np.where(hs <= 4, 1, 2))
feats = g["config"]["features"]; X = d[feats].values.astype(np.float32)
mu, sc = np.array(g["scaler_mean"], np.float32), np.array(g["scaler_scale"], np.float32)
ts = d["Timestamp"].values.astype("datetime64[s]").astype(np.int64)
# luoi 10 phut
grid = np.arange((ts[0] // 600 + 1) * 600, ts[-1] + 1, 600)
idx_end = np.searchsorted(ts, grid, side="right") - 1          # mau cuoi <= t
ok = (idx_end >= 14)
ok &= np.where(ok, (ts[idx_end] > grid - 300), False)              # mau cuoi khong qua 5 phut
ok &= np.where(ok, (ts[idx_end] - ts[np.maximum(idx_end - 14, 0)]) <= 20 * 60, False)  # 15 mau lien tuc
grid, idx_end = grid[ok], idx_end[ok]
W = np.stack([X[i - 14:i + 1] for i in idx_end])
sess = ort.InferenceSession("models/gru_classifier.onnx", providers=["CPUExecutionProvider"])
logits = np.concatenate([sess.run(None, {"input": ((W[i:i+4096] - mu) / sc)})[0] for i in range(0, len(W), 4096)])
p = np.exp(logits - logits.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
risk = p.argmax(1); sev = p @ np.array([0, 0.5, 1.0])
seg = np.concatenate([[0], np.cumsum(np.diff(grid) > 600)])          # doan lien tuc
day = pd.to_datetime(grid, unit="s")
dn = day.normalize(); cum = np.arange(len(grid)) / len(grid)
# chia theo thoi gian ~60/20/20, cat dung ranh gioi ngay
b1 = dn[np.searchsorted(cum, 0.6)]; b2 = dn[np.searchsorted(cum, 0.8)]
split = np.where(dn < b1, 0, np.where(dn < b2, 1, 2))  # 0 train, 1 val, 2 test
print("ranh gioi:", b1.date(), b2.date())
np.savez("trace_steps.npz", t=grid, p=p.astype(np.float32), risk=risk, sev=sev.astype(np.float32), seg=seg, split=split,
         formula=d["label"].values[idx_end])
print("buoc 10 phut:", len(grid), "| doan lien tuc:", seg.max() + 1)
print("GRU khop nhan cong thuc:", (risk == d["label"].values[idx_end]).mean())
for s, nm in enumerate(["train", "val", "test"]):
    m = split == s; print(nm, m.sum(), "buoc | Normal/Warning/Danger %:", np.round(np.bincount(risk[m], minlength=3) / m.sum() * 100, 1))
