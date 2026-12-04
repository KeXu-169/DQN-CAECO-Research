"""A4 (do lai P2 voi nhieu mau hon) tren Raspberry Pi 5: tao kich ban mang that bang tc netem (CHI ap len luu luong toi Cloud), do loi goi P1/P2.
Dung: sudo $(which python3) pi_p2_test.py <IP_Cloud> [interface, mac dinh wlan0]
- P1: POST /forecast?node_id=node1 (LSTM)     - P2 (xap xi): POST /chat (LLM qua RAG, giong do tre AI Agent)"""
import sys, time, json, subprocess, statistics as st, urllib.request, csv, numpy as np
CLOUD = sys.argv[1]; IF = sys.argv[2] if len(sys.argv) > 2 else "wlan0"; PORT = 8000
SCEN = [("good", None), ("moderate", "delay 75ms 25ms loss 2%"), ("poor", "delay 225ms 75ms loss 4%"),
        ("unstable", "delay 300ms 270ms distribution normal loss 7.5%")]
N2 = 30   # 30 lan P2 moi kich ban (lan truoc chi 5 lan)
def sh(c): subprocess.run(c, shell=True, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def clear(): sh(f"tc qdisc del dev {IF} root")
def apply(rule):
    clear()
    if not rule: return
    sh(f"tc qdisc add dev {IF} root handle 1: prio")
    sh(f"tc qdisc add dev {IF} parent 1:3 handle 30: netem {rule}")
    sh(f"tc filter add dev {IF} protocol ip parent 1:0 prio 3 u32 match ip dst {CLOUD}/32 flowid 1:3")
def call(url, data=None, timeout=10):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode() if data else b"", headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=timeout).read(); return True, time.time() - t0
    except Exception: return False, time.time() - t0
rows = []
try:
    for name, rule in SCEN:
        apply(rule); time.sleep(2); res = {}
        for tag, n, url, data, to in [("P2", N2, f"http://{CLOUD}:{PORT}/chat", {"question": "Cai be xanh bi heo la khi troi nang thi xu ly the nao?", "history": []}, 60)]:
            out = []
            for i in range(n):
                out.append(call(url, data, to)); print(f'  {name} {tag} lan {i + 1}/{n}: {out[-1][1]:.1f} s', flush=True)
            ok = [t for s, t in out if s]
            with open('pi_p2_raw.csv', 'a') as fr: fr.writelines(f'{name},{int(s_)},{t:.3f}\n' for s_, t in out)
            r = dict(scenario=name, call=tag, n=n, success_pct=100 * len(ok) / n, lat_med_s=st.median(ok) if ok else float("nan"),
                     lat_p95_s=float(np.percentile(ok, 95)) if ok else float("nan"), max_wait_s=max(t for _, t in out)); rows.append(r)
            print(f"{name:12s} {tag}: thanh cong {r['success_pct']:5.1f}% | tre trung vi {r['lat_med_s']:.2f} s, p95 {r['lat_p95_s']:.2f} s | cho lau nhat {r['max_wait_s']:.1f} s", flush=True)
finally:
    clear(); print("Da go bo netem.")
with open("pi_p2_result.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("Da luu pi_p2_result.csv")
