"""A2 - phan tich do nhay baseline: luoi cooldown C x nguong leo thang K x hysteresis H; chon tren validation, bao cao tren test."""
import sys, itertools, numpy as np, pandas as pd
from policies import RuleCooldown
from metrics import run_episodes
envname = sys.argv[1] if len(sys.argv) > 1 else "sim"
if envname == "sim":
    from env import CAECOEnv
    val = lambda p: pd.DataFrame(run_episodes(p, lambda: CAECOEnv(), n=50, seed=5000))
else:
    from trace_env import TraceEnv, test_episodes
    def val(p):
        rows = []
        for r in range(5):
            for j, st in enumerate(test_episodes("val")):
                rows += run_episodes(p, lambda st=st: TraceEnv("val", episode_len=144, start=st), n=1, seed=1000 * r + j)
        return pd.DataFrame(rows)
rows = []
for C, K, H in itertools.product([0, 10, 20, 30], [1, 2, 3, 4, 5], [1, 2, 3]):
    d = val(RuleCooldown(C, K, H))
    rows.append(dict(C=C, K=K, H=H, reward=d.reward.mean(), calls=d.cloud_calls.mean(), dup=d.duplicate.mean(), missed=d.danger_missed.sum()))
T = pd.DataFrame(rows).sort_values("reward", ascending=False); T.to_csv(f"results/A2_rule_grid_{envname}.csv", index=False)
print(T.head(8).round(1).to_string(index=False)); print("\nTheo cooldown (tot nhat moi muc C):"); print(T.groupby("C").head(1).round(1).to_string(index=False))
