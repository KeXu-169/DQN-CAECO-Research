"""A1 (lam lai) - Tao chuoi trang thai theo thoi gian tu bo du lieu moi (khong ro ri):
train = du lieu tong hop thang 6 (01-30/06), val = do that 06-11/07, test = do that 12-31/07.
Dung dung mo hinh GRU da huan luyen lai (kltn_v3) va dung quy uoc Split/Source nhu KLTN.
Cua so (15 mau) va doan lien tuc khong duoc di qua ranh gioi Split hoac khoang dut > MAX_GAP_MIN."""
import json, numpy as np, pandas as pd, onnxruntime as ort, os

DATA = "../shared_input_data/dataset_labeled.csv"
GRU_DIR = "../shared_input_data/gru_for_trace"
MAX_GAP_MIN = 5
WINDOW = 15
GRID_SEC = 600  # luoi 10 phut, giong A1 cu

g = json.load(open(f"{GRU_DIR}/gru_config.json"))
feats = g["config"]["features"]
mu, sc = np.array(g["scaler_mean"], np.float32), np.array(g["scaler_scale"], np.float32)

d = pd.read_csv(DATA, parse_dates=["Timestamp"]).sort_values("Timestamp", kind="stable").reset_index(drop=True)
assert set(d["Split"]) == {"train", "val", "test"}
assert set(d.loc[d.Split == "train", "Source"]) == {"synthetic"}
assert set(d.loc[d.Split.isin(["val", "test"]), "Source"]) == {"real"}

gap = d.Timestamp.diff().dt.total_seconds().div(60).fillna(1e9) > MAX_GAP_MIN
d["segment"] = (gap | (d.Split != d.Split.shift())).cumsum()
X = d[feats].values.astype(np.float32)

sess = ort.InferenceSession(f"{GRU_DIR}/gru_classifier.onnx", providers=["CPUExecutionProvider"])

def run_gru(Xw):
    out = []
    for i in range(0, len(Xw), 4096):
        out.append(sess.run(None, {"input": (Xw[i:i + 4096] - mu) / sc})[0])
    return np.concatenate(out)

rows = []  # t(epoch s), risk, sev, seg, split, label_formula
for seg_id, idxs in d.groupby("segment").indices.items():
    idxs = np.sort(idxs)
    if len(idxs) < WINDOW:
        continue
    sub = d.iloc[idxs]
    ts = sub["Timestamp"].values.astype("datetime64[s]").astype(np.int64)
    split = sub["Split"].iloc[0]
    # luoi 10 phut trong doan nay, lay mau cuoi <= moc, phai co du 15 mau lien tuc TRONG CUNG doan
    t0 = (ts[0] // GRID_SEC + 1) * GRID_SEC
    grid = np.arange(t0, ts[-1] + 1, GRID_SEC)
    if len(grid) == 0:
        continue
    pos_end = np.searchsorted(ts, grid, side="right") - 1
    ok = (pos_end >= WINDOW - 1) & (ts[pos_end] > grid - 300)
    grid, pos_end = grid[ok], pos_end[ok]
    if len(grid) == 0:
        continue
    Xloc = X[idxs]
    W = np.stack([Xloc[i - WINDOW + 1:i + 1] for i in pos_end])
    logits = run_gru(W)
    p = np.exp(logits - logits.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
    risk = p.argmax(1); sev = p @ np.array([0, 0.5, 1.0])
    lab = sub["Label"].values[pos_end]
    for k in range(len(grid)):
        rows.append((grid[k], risk[k], sev[k], seg_id, split, lab[k], p[k, 0], p[k, 1], p[k, 2]))

T = pd.DataFrame(rows, columns=["t", "risk", "sev", "seg0", "split_name", "label_formula", "p0", "p1", "p2"]).sort_values("t").reset_index(drop=True)
# doan lien tuc lai (lien tiep <= GRID_SEC va cung split) de TraceEnv dung dung logic cu
gap2 = T["t"].diff().fillna(0) > GRID_SEC
same_split = T["split_name"] == T["split_name"].shift()
T["seg"] = (gap2 | ~same_split).cumsum()
split_map = {"train": 0, "val": 1, "test": 2}
T["split"] = T["split_name"].map(split_map)
p = T[["p0", "p1", "p2"]].values.astype(np.float32)

np.savez("trace_steps.npz", t=T["t"].values, p=p, risk=T["risk"].values.astype(np.int64),
         sev=T["sev"].values.astype(np.float32), seg=T["seg"].values.astype(np.int64),
         split=T["split"].values.astype(np.int64), formula=T["label_formula"].values.astype(np.int64))

print("tong so buoc 10 phut:", len(T), "| doan lien tuc:", T["seg"].max() + 1)
print("GRU khop nhan cong thuc:", (T["risk"].values == T["label_formula"].values).mean())
for nm, s in split_map.items():
    m = T["split"].values == s
    print(nm, int(m.sum()), "buoc | Normal/Warning/Danger %:", np.round(np.bincount(T["risk"].values[m], minlength=3) / m.sum() * 100, 1))
