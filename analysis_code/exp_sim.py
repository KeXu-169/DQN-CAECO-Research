"""A2 + A3 + A6 tren moi truong mo phong cua luan van (200 episode, seed 99)."""
import glob, json, numpy as np, pandas as pd, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
from env import CAECOEnv
from policies import RuleThesis, RuleCooldown, OnnxDQN, SB3DQN
from metrics import run_episodes
from stats_utils import boot_ci, paired
mk = lambda: CAECOEnv()
pols = [OnnxDQN("models/dqn_caeco_thesis.onnx", "DQN-CAECO (thesis model)"), RuleThesis()] + [RuleCooldown(c) for c in (10, 20, 30)]
seeds = sorted(glob.glob("models/dqn_sim_seed*.zip"))
res = {}
for f in seeds:
    sd = f.split("seed")[1].split(".")[0]; res[f"DQN seed {sd}"] = pd.DataFrame(run_episodes(SB3DQN(DQN.load(f, device="cpu"), sd), mk))
for p in pols: res[p.name] = pd.DataFrame(run_episodes(p, mk))
rows = []
for k, df in res.items():
    rows.append(dict(policy=k, reward=df.reward.mean(), reward_sd=df.reward.std(), cloud_calls=df.cloud_calls.sum(), duplicate=df.duplicate.sum(),
                     danger_missed=df.danger_missed.sum(), p0_in_warning=df.p0_in_warning.sum() / df.warn_steps.sum() * 100))
T = pd.DataFrame(rows); T.to_csv("results/A2A3_sim_table.csv", index=False); print(T.round(1).to_string(index=False))
# A3: tong hop 5 seed (mean +- SD giua cac seed) + CI95 bootstrap theo episode
dq = [res[k] for k in res if k.startswith("DQN seed")]
if dq:
    per_seed = np.array([d.reward.mean() for d in dq]); ep_mean = np.mean([d.reward.values for d in dq], 0)
    calls = np.array([d.cloud_calls.sum() for d in dq]); dup = np.array([d.duplicate.sum() for d in dq])
    print(f"\nA3 DQN {len(dq)} seed: reward {per_seed.mean():.0f} +- {per_seed.std(ddof=1):.0f} (giua seed), CI95 {boot_ci(ep_mean).round(0)}")
    print(f"   cloud calls {calls.mean():.0f} +- {calls.std(ddof=1):.0f} | duplicate {dup.mean():.0f} +- {dup.std(ddof=1):.0f} | danger missed {sum(d.danger_missed.sum() for d in dq)}")
    print("\nA6 so sanh (DQN trung binh 5 seed - baseline), theo episode:")
    out = []
    for b in [RuleThesis().name] + [RuleCooldown(c).name for c in (10, 20, 30)]:
        B = res[b]
        for m in ["reward", "cloud_calls", "duplicate"]:
            a = np.mean([d[m].values for d in dq], 0); md, lo, hi, p = paired(a, B[m].values)
            out.append(dict(baseline=b, metric=m, diff=md, ci_lo=lo, ci_hi=hi, p_wilcoxon=p))
    S = pd.DataFrame(out); S.to_csv("results/A6_sim_stats.csv", index=False); print(S.round(3).to_string(index=False))
