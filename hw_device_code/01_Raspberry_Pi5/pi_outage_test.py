"""Do that tren Raspberry Pi 5: DQN-CAECO co xet mang vs Rule tot nhat (C10 K3 H1) khi mang toi Cloud thay doi.
- Du lieu cay: chuoi muc rui ro that cua tap test (do GRU tinh tu cua so 15 mau), moi buoc = 1 chu ky 10 phut (chay nhanh, khong cho 10 phut).
- Mang: lich 5 muc (good/moderate/poor/unstable/unavailable) sinh truoc bang chuoi Markov kich ban 'outage' voi seed co dinh,
  ap that bang tc netem CHI len luu luong toi Cloud. Hai chinh sach chay tren CUNG lich mang va CUNG du lieu (so sanh ghep cap).
- Trang thai mang dua vao DQN duoc DO THAT moi buoc bang ping toi Cloud (khong lay tu lich).
- CPU, RAM: doc that tu Raspberry Pi 5.
- Goi Cloud that: P1 = POST /forecast (cho toi da 10 s), P2 = POST /chat (cho toi da 60 s). P3 xu ly tai Edge.
Dung: sudo $(which python3) pi_outage_test.py <IP_Cloud> [interface=wlan0] [so_doan=1, khong con dung] [seed_lich_mang=100]
Ket qua: pi_outage_steps.csv (tung buoc), pi_outage_summary.csv (tong hop). Chay lai se bo qua doan da xong.

BAN DA SUA (30/11), 2 loi:
1) Model ONNX cu (models/dqn_caeco_net_seed0.onnx) la ban EXPORT CU, lech voi model .zip dang dung cho
   moi so lieu chinh thuc (146/500 quyet dinh khac nhau tren trang thai ngau nhien). Da export lai dung
   (models/dqn_caeco_net_seed0_fixed.onnx, khop 1000/1000 voi model hien dung, 5000/5000 voi dqn_weights.h
   da sinh cho ESP32).
2) Script goc chon "ngay" bang N*144 CHI SO MANG lien tiep, KHONG kiem tra xem cac chi so do co nam
   trong CUNG MOT doan ghi lien tuc (cot 'seg') hay khong -> tung bi chon phai mot "ngay" thuc chat gom
   nhieu doan rac roi rac (node mat ket noi giua chung), trai dai nhieu ngay lich thuc, va khong co
   Danger nao lien tuc that. Ban sua nay quet TAT CA doan lien tuc THAT (seg khong doi) voi nhieu do dai
   khac nhau va chon dung doan GIAU Danger nhat (P3 - hanh dong an toan khan cap - chi kich hoat o muc
   Danger, day la phan quan trong nhat can kiem chung tren phan cung that).
"""
import sys, os, time, json, csv, subprocess, re, urllib.request, numpy as np, onnxruntime as ort
CLOUD = sys.argv[1]; IF = sys.argv[2] if len(sys.argv) > 2 else "wlan0"; NDAY = int(sys.argv[3]) if len(sys.argv) > 3 else 1; PORT = 8000
SEED0 = int(sys.argv[4]) if len(sys.argv) > 4 else 100   # seed cua lich mang (lan dau = 100)
SUF = "" if SEED0 == 100 else f"_s{SEED0}"; F_SUM, F_STEP = f"pi_outage_summary{SUF}.csv", f"pi_outage_steps{SUF}.csv"
RULES = [None, "delay 75ms 25ms loss 2%", "delay 225ms 75ms loss 4%", "delay 300ms 270ms distribution normal loss 7.5%", "loss 100%"]
NAMES = ["good", "moderate", "poor", "unstable", "unavailable"]
P_OUT = np.array([[.95, .02, .01, .01, .01], [.05, .9, .02, .02, .01], [.02, .05, .88, .03, .02], [.02, .02, .03, .9, .03], [.06, 0, 0, 0, .94]])  # giong net_model.py
DRY = os.environ.get("DRY") == "1"   # chi de kiem tra code tren may khong co Cloud
D = np.load("trace_test.npz"); n = len(D["risk"]); seg = D["seg"]

def contiguous_runs():
    """Danh sach (run_start, run_end) cac doan ghi LIEN TUC THAT (seg khong doi)."""
    runs = []; run_start = 0
    for i in range(1, n + 1):
        if i == n or seg[i] != seg[i - 1]:
            runs.append((run_start, i)); run_start = i
    return runs

def best_real_window(L_candidates=(144, 120, 96, 72, 48, 42, 36, 24, 16)):
    """Quet TAT CA doan lien tuc that, voi nhieu do dai L khac nhau, chon doan (start, L) co
    nhieu buoc Danger nhat (roi den Warning+Danger, roi den L dai hon) -- KHONG ep L=144 co dinh,
    vi mot "ngay" 144 buoc lien tuc that co the khong ton tai hoac khong co Danger nao ca."""
    runs = contiguous_runs(); best = None  # (danger, risk_total, L, start)
    for (rs, re_) in runs:
        for L in L_candidates:
            if re_ - rs < L: continue
            for s in range(rs, re_ - L + 1):
                dcount = int((D["risk"][s:s + L] == 2).sum())
                rcount = int((D["risk"][s:s + L] > 0).sum())
                key = (dcount, rcount, L)
                if best is None or key > best[:3]:
                    best = (dcount, rcount, L, s)
    return best  # dcount, rcount, L, start

dcount, rcount, L, st0 = best_real_window()
days = [st0]
print(f"Doan lien tuc THAT duy nhat duoc dung (quet tat ca do dai co the, uu tien nhieu Danger nhat): "
      f"start={st0}, L={L} buoc, Danger={dcount}, Warning+Danger={rcount}. "
      f"(NDAY={NDAY} bi bo qua: chi co 1 doan lien tuc that dang gia tri de danh gia an toan P3; "
      f"neu muon chay them doan khac, sua best_real_window() hoac chon start thu cong.)")
sess = ort.InferenceSession("models/dqn_caeco_net_seed0_fixed.onnx", providers=["CPUExecutionProvider"]); inp = sess.get_inputs()[0].name
CUR = [0]
def sh(c):
    if DRY: return
    subprocess.run(c, shell=True, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def clear(): sh(f"tc qdisc del dev {IF} root")
def apply(rule):
    clear()
    if rule is None: return
    sh(f"tc qdisc add dev {IF} root handle 1: prio"); sh(f"tc qdisc add dev {IF} parent 1:3 handle 30: netem {rule}")
    sh(f"tc filter add dev {IF} protocol ip parent 1:0 prio 3 u32 match ip dst {CLOUD}/32 flowid 1:3")
def measure_net():
    if DRY: return [0, .25, .5, .75, 1.0][CUR[0]], 0.0, 1.0, 0.0
    """10 goi ping cach 0.2 s -> (gia tri trang thai mang 0..1, loss %, rtt TB ms, mdev ms)"""
    out = subprocess.run(f"ping -c 10 -i 0.2 -W 1 {CLOUD}", shell=True, capture_output=True, text=True).stdout
    loss = float(re.search(r"([\d.]+)% packet loss", out).group(1)) if "packet loss" in out else 100.0
    m = re.search(r"= [\d.]+/([\d.]+)/[\d.]+/([\d.]+) ms", out); avg, mdev = (float(m.group(1)), float(m.group(2))) if m else (float("nan"), float("nan"))
    if loss >= 100: v = 1.0
    elif loss >= 5 or mdev > 100: v = 0.75
    elif avg > 150: v = 0.5
    elif avg > 40: v = 0.25
    else: v = 0.0
    return v, loss, avg, mdev
def cpu_ram():
    try:
        import psutil; return psutil.cpu_percent(interval=None) / 100, psutil.virtual_memory().percent / 100
    except Exception:
        l = open("/proc/loadavg").read().split()[0]; mi = dict(x.split(":") for x in open("/proc/meminfo").read().splitlines()[:3])
        tot = float(mi["MemTotal"].split()[0]); av = float(mi["MemAvailable"].split()[0]); return min(float(l) / 4, 1.0), 1 - av / tot
def call(level):
    if DRY: return (CUR[0] != 4), ([0.15, 0.3, 0.58, 0.82, 10][CUR[0]] if level == 1 else [23, 24.4, 24.7, 24.7, 60][CUR[0]])
    url, data, to = (f"http://{CLOUD}:{PORT}/forecast?node_id=node1", None, 10) if level == 1 else \
                    (f"http://{CLOUD}:{PORT}/chat", {"question": "Cai be xanh dang co dau hieu canh bao, can xu ly the nao?", "history": []}, 60)
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode() if data else b"", headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=to).read(); return True, time.time() - t0
    except Exception: return False, time.time() - t0
class Rule:   # Rule tot nhat C10 K3 H1 (giong policies.RuleCooldown)
    def __init__(s, C=10, K=3, H=1): s.C, s.K, s.H = C, K, H; s.esc = False; s.nr = 0; s.wr = 0
    def __call__(s, st):
        risk = round(st[0] * 2); since = st[5] * 120
        if risk == 0:
            s.nr += 1; s.wr = 0
            if s.nr >= s.H: s.esc = False
            return 0
        s.nr = 0; s.wr += 1
        if s.wr >= s.K: s.esc = True
        if risk == 2: return 3
        if since < s.C: return 0
        return 2 if s.esc else 1
def dqn(st): return int(np.argmax(sess.run(None, {inp: np.asarray(st, np.float32)[None]})[0]))
done = set()
if os.path.exists(F_SUM):
    done = {(r["policy"], int(r["start"])) for r in csv.DictReader(open(F_SUM))}
fs = open(F_STEP, "a", newline=""); ws = csv.writer(fs)
if fs.tell() == 0: ws.writerow(["policy", "start", "step", "net_true", "net_measured", "loss_pct", "rtt_ms", "risk", "action", "ok", "latency_s", "decide_ms"])
try:
    for d_i, st0 in enumerate(days):
        sched = [0]; rng = np.random.default_rng(SEED0 + d_i)
        for _ in range(L - 1): sched.append(int(rng.choice(5, p=P_OUT[sched[-1]])))
        for pname in ["DQN-CAECO", "Rule C10 K3 H1"]:
            if (pname, st0) in done: print("bo qua (da xong):", pname, st0); continue
            pol = dqn if pname == "DQN-CAECO" else Rule(); cd, cons = 120.0, 0
            S = dict(calls=0, ok=0, failed=0, wait_s=0.0, p1=0, p2=0, p3=0, danger=0, danger_missed=0, t0=time.time())
            for k in range(min(L, n - st0)):
                i = st0 + k
                if k > 0 and D["seg"][i] != D["seg"][i - 1]: cd, cons = 120.0, 0
                risk = int(D["risk"][i]); cons = 0 if risk == 0 else min(cons + 1, 20)
                CUR[0] = sched[k]; apply(RULES[sched[k]]); time.sleep(0 if DRY else 0.3)
                v, loss, rtt, mdev = measure_net(); cpu, ram = cpu_ram()
                st = np.array([risk / 2, float(D["sev"][i]), v, cpu, ram, min(cd, 120) / 120, cons / 20], np.float32)
                t0 = time.perf_counter(); a = pol(st); dms = (time.perf_counter() - t0) * 1000
                ok, lat = True, 0.0
                if risk == 2: S["danger"] += 1; S["danger_missed"] += (a == 0)
                if a in (1, 2):
                    ok, lat = call(a); S["calls"] += 1; S["ok"] += ok; S["failed"] += (not ok); S["wait_s"] += lat; S["p1" if a == 1 else "p2"] += 1
                    cd = 0.0 if ok else min(cd + 10, 120)
                elif a == 3: S["p3"] += 1; cd = 0.0
                else: cd = min(cd + 10, 120)
                ws.writerow([pname, st0, k, NAMES[sched[k]], v, loss, rtt, risk, a, int(ok), round(lat, 3), round(dms, 3)]); fs.flush()
                if k % 24 == 0: print(f"{pname} | doan {d_i + 1}/{len(days)} | buoc {k}/{L} | goi {S['calls']} (that bai {S['failed']}) | cho {S['wait_s']:.0f} s", flush=True)
            S["run_min"] = (time.time() - S.pop("t0")) / 60
            row = dict(policy=pname, start=st0, sched_seed=SEED0, **{k: round(v, 2) if isinstance(v, float) else v for k, v in S.items()})
            new = not os.path.exists(F_SUM)
            with open(F_SUM, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=row.keys())
                if new: w.writeheader()
                w.writerow(row)
            print("XONG:", row, flush=True)
finally:
    clear(); fs.close(); print("Da go bo netem.")
