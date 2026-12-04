"""B5 - Nhieu Edge node dung chung 1 Cloud (mo phong, thoi gian phuc vu lay tu do that tren Pi:
P1 = 0.15 s, P2 (LLM) = 23 s, Cloud xu ly LLM tuan tu). Moi node chay 1 doan du lieu that khac nhau tren tap test."""
import glob, numpy as np, pandas as pd, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
from env_net import make
from policies import RuleCooldown, SB3DQN
from trace_env import TR
from tuned import tuned_net
T_P1, T_P2, STEP_S = 0.15, 23.0, 600.0
class AlwaysCloud:
    name = "Always Cloud (P2 every cycle, P3 on Danger)"
    def reset(self): pass
    def __call__(self, s): return 3 if round(s[0] * 2) == 2 else 2
n_test = int((TR["split"] == 2).sum()); L = 144
def run(make_pol, N, rep):
    pols = [make_pol() for _ in range(N)]; envs = []; states = []
    for i in range(N):
        st = int((i * 131 + rep * 37) % (n_test - L - 1))
        e = make("trace", "mixed", split="test", episode_len=L, start=st); s, _ = e.reset(seed=rep * 100 + i); pols[i].reset(); envs.append(e); states.append(s)
    busy, waits, calls, dm, alive = [], [], 0, 0, [True] * N
    for t in range(L):
        acts = []
        for i in range(N):
            if not alive[i]: continue
            a = pols[i](states[i]); acts.append(a); dm += (round(states[i][0] * 2) == 2 and a == 0)
            s, r, te, tr, info = envs[i].step(a); states[i] = s; alive[i] = not (te or tr)
        n1, n2 = acts.count(1), acts.count(2); calls += n1 + n2
        busy.append(min(1.0, (n1 * T_P1 + n2 * T_P2) / STEP_S)); waits += [T_P2 * (k + 1) for k in range(n2)]
        if not any(alive): break
    return dict(calls_per_step=calls / (t + 1), cloud_busy_pct=100 * np.mean(busy), p95_p2_wait_s=float(np.percentile(waits, 95)) if waits else 0.0,
                max_p2_wait_s=max(waits) if waits else 0.0, danger_missed=dm)
net_models = [DQN.load(f, device="cpu") for f in sorted(glob.glob("models/dqn_net_seed*.zip"))]
POL = {"DQN-CAECO network-aware": lambda k=[0]: SB3DQN(net_models[(k.__setitem__(0, k[0] + 1) or k[0]) % len(net_models)], "net"),
       "Tuned rule": lambda: tuned_net(), "Always Cloud": lambda: AlwaysCloud()}
rows = []
for N in [1, 3, 5, 10, 20]:
    for name, mk in POL.items():
        R = pd.DataFrame([run(mk, N, rep) for rep in range(5)]).mean(); R["N"] = N; R["policy"] = name; rows.append(R)
    print("xong N =", N, flush=True)
D = pd.DataFrame(rows)[["N", "policy", "calls_per_step", "cloud_busy_pct", "p95_p2_wait_s", "max_p2_wait_s", "danger_missed"]]
D.to_csv("results/B5_multinode.csv", index=False); print(D.round(2).to_string(index=False))
