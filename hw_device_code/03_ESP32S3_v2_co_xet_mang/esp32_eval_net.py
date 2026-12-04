# esp32_eval_net.py - Chay DQN-CAECO co xet mang TREN ESP32-S3 voi du lieu that tap test (12/07-31/07)
# va mo hinh mang da hieu chinh theo so do Raspberry Pi 5. Moi buoc gui trang thai cho ESP32-S3, nhan hanh dong,
# so voi hanh dong cua ban ONNX tren may tinh, va do thoi gian suy luan tren chip.
# Dung: python esp32_eval_net.py COM5        (Windows)  |  python esp32_eval_net.py /dev/ttyACM0
import sys, csv, numpy as np, onnxruntime as ort
from esp_link import ESP
from env_net import make
from trace_env import test_episodes
PORT = sys.argv[1]; REP = int(sys.argv[2]) if len(sys.argv) > 2 else 2
esp = ESP(PORT)
sess = ort.InferenceSession("models/dqn_caeco_net_seed0_fixed.onnx", providers=["CPUExecutionProvider"]); inp = sess.get_inputs()[0].name
def onnx_act(s): return int(np.argmax(sess.run(None, {inp: np.asarray(s, np.float32)[None]})[0]))
rows = []; T = []; agree = steps = 0
for sc in ["mixed", "outage"]:
    for r in range(REP):
        for j, st in enumerate(test_episodes("test")):
            env = make("trace", sc, split="test", episode_len=144, start=st); s, _ = env.reset(seed=1000 * r + j); done = False
            R = calls = fail = wait = dm = 0
            while not done:
                a, us = esp.ask("D", s); T.append(us); agree += (a == onnx_act(s)); steps += 1
                if round(s[0] * 2) == 2 and a == 0: dm += 1
                s, rew, te, tr, info = env.step(a); R += rew; done = te or tr
                if a in (1, 2): calls += 1; fail += (not info["call_ok"]); wait += info["latency"]
            rows.append(dict(scenario=sc, rep=r, day=j, reward=R, calls=calls, failed=fail, wait_s=wait, danger_missed=dm))
        print(f"xong {sc} lan {r + 1}/{REP}", flush=True)
with open("esp32_net_result.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print(f"\nSo buoc: {steps} | Hanh dong ESP32-S3 trung ONNX: {agree}/{steps}")
print(f"Suy luan DQN tren ESP32-S3: trung vi {np.median(T):.0f} us, p95 {np.percentile(T, 95):.0f} us, max {max(T)} us")
for sc in ["mixed", "outage"]:
    q = [x for x in rows if x["scenario"] == sc]
    print(f"{sc:7s}: reward {np.mean([x['reward'] for x in q]):.1f} | goi Cloud {np.mean([x['calls'] for x in q]):.1f} | that bai {np.mean([x['failed'] for x in q]):.1f} | cho Cloud {np.mean([x['wait_s'] for x in q]):.0f} s/ngay | bo sot Danger {sum(x['danger_missed'] for x in q)}")
print("Da luu esp32_net_result.csv")
