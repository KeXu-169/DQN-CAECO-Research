"""A2 (lam lai) - Do tham so rule tren toan bo du lieu ngoai tap test (train + validation, co Danger),
vi tap validation rieng khong co Danger. Lam cho 2 moi truong:
 (1) du lieu that, mang mac dinh: luoi C x K x H
 (2) du lieu that + mang hon hop (mo hinh mang da hieu chinh): luoi C x K x H x skip x down"""
import itertools, numpy as np, pandas as pd
from policies import RuleCooldown
from policies_net import RuleNet
from metrics import run_episodes
from trace_env import TraceEnv, test_episodes
from env_net import make
starts = test_episodes("trainval")
def ev_trace(p, rep=3):
    rows = []
    for r in range(rep):
        for j, st in enumerate(starts):
            rows += run_episodes(p, lambda st=st: TraceEnv("trainval", episode_len=144, start=st), n=1, seed=7000 + 1000 * r + j)
    return pd.DataFrame(rows).reward.mean()
def ev_net(p, rep=3):
    tot = []
    for r in range(rep):
        for j, st in enumerate(starts):
            env = make("trace", "mixed", load=(0.2, 0.8), split="trainval", episode_len=144, start=st)
            s, _ = env.reset(seed=7000 + 1000 * r + j); p.reset(); done = False; R = 0
            while not done:
                s, rew, te, tr, _ = env.step(p(s)); R += rew; done = te or tr
            tot.append(R)
    return float(np.mean(tot))
G = list(itertools.product([0, 10, 20, 30], [1, 2, 3, 4, 5], [1, 2, 3]))
T1 = pd.DataFrame([dict(C=C, K=K, H=H, reward=ev_trace(RuleCooldown(C, K, H))) for C, K, H in G]).sort_values("reward", ascending=False)
T1.to_csv("results/A2_rule_cv_trace.csv", index=False); print(T1.head(5).to_string(index=False), flush=True)
rows = []
for C, K, H in G:
    for skip in [False, True]:
        for down in [None, 0.5, 0.75]:
            rows.append(dict(C=C, K=K, H=H, skip=skip, down=down, reward=ev_net(RuleNet(C, K, H, skip, down))))
T2 = pd.DataFrame(rows).sort_values("reward", ascending=False); T2.to_csv("results/A2_rule_cv_net.csv", index=False); print(T2.head(8).to_string(index=False))
