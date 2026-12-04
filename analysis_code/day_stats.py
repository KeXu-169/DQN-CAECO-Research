"""Kiem tra them cho A6: 70 episode = 7 ngay test x 10 lan lap (khong doc lap hoan toan).
Gop theo ngay (trung binh cac lan lap va cac seed) -> n = 7 cap, kiem dinh Wilcoxon chinh xac (exact) va
bootstrap phan tang (lay mau lai ngay, roi lay mau lai lan lap trong ngay)."""
import glob, numpy as np, pandas as pd, torch
from scipy.stats import wilcoxon
torch.set_num_threads(1)
from stable_baselines3 import DQN
from trace_env import TraceEnv, test_episodes
from env_net import make
from policies import SB3DQN
from tuned import tuned_trace
starts = test_episodes("test"); REP = 10
def run(pol, net=None, load=(0.2, 0.8)):
    rows = []
    for r in range(REP):
        for j, st in enumerate(starts):
            env = TraceEnv("test", episode_len=144, start=st) if net is None else make("trace", net, load=load, split="test", episode_len=144, start=st)
            s, _ = env.reset(seed=1000 * r + j); pol.reset(); done = False; R = calls = fail = lat = 0
            while not done:
                a = pol(s); s, rew, te, tr, info = env.step(a); R += rew; done = te or tr
                if a in (1, 2):
                    calls += 1
                    if net is not None: fail += (not info["call_ok"]); lat += info["latency"]
            rows.append(dict(day=j, rep=r, reward=R, calls=calls, failed=fail, wait_s=lat))
    return pd.DataFrame(rows)
def hboot(A, B, n=10000, rng=np.random.default_rng(0)):
    """A, B: mang [ngay, lan lap] da ghep cap. Lay mau lai ngay, roi lay mau lai lan lap trong moi ngay."""
    D = A - B; nd, nr = D.shape; out = np.empty(n)
    for i in range(n):
        d = rng.integers(0, nd, nd); out[i] = np.mean([D[k, rng.integers(0, nr, nr)].mean() for k in d])
    return np.percentile(out, [2.5, 97.5])
def compare(tag, dq_list, rule, metric):
    A = np.mean([d.pivot(index="day", columns="rep", values=metric).values for d in dq_list], 0)
    B = rule.pivot(index="day", columns="rep", values=metric).values
    a, b = A.mean(1), B.mean(1); diff = a - b
    p = wilcoxon(a, b, method="exact").pvalue if np.any(diff != 0) else 1.0
    lo, hi = hboot(A, B)
    better = int((diff > 0).sum()) if metric == "reward" else int((diff < 0).sum())
    return dict(setting=tag, metric=metric, dqn=a.mean(), rule=b.mean(), diff=diff.mean(), ci_lo=lo, ci_hi=hi, p_exact=p, days_better=f"{better}/7",
                per_day=" ".join(f"{x:+.1f}" for x in diff))
rule = tuned_trace(); out = []
dq = [run(SB3DQN(DQN.load(f, device="cpu"), "t")) for f in sorted(glob.glob("models/dqn_trace_seed*.zip"))]
rr = run(rule); out.append(compare("Real data (no network model)", dq, rr, "reward")); print(out[-1], flush=True)
for sc, ld, lab in [("good", (0.2, 0.8), "Network good"), ("outage", (0.2, 0.8), "Network outage"), ("mixed", (0.1, 0.4), "Network mixed")]:
    dq = [run(SB3DQN(DQN.load(f, device="cpu"), "n"), sc, ld) for f in sorted(glob.glob("models/dqn_net_seed*.zip"))]
    rr = run(rule, sc, ld)
    for m in ["reward", "failed", "wait_s"]:
        out.append(compare(lab, dq, rr, m)); print(out[-1], flush=True)
T = pd.DataFrame(out); T.to_csv("results/A6_day_level.csv", index=False); print(T.round(3).to_string(index=False))
