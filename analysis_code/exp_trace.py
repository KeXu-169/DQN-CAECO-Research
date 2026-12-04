"""A1 + A2 + A3 + A6 tren du lieu that (trace-driven), danh gia tren tap TEST (16 ngay cuoi, khong dung khi huan luyen)."""
import glob, numpy as np, pandas as pd, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
from trace_env import TraceEnv, test_episodes
from policies import RuleThesis, RuleCooldown, OnnxDQN, SB3DQN
from metrics import run_episodes
from tuned import tuned_trace
TUNED = tuned_trace()
from stats_utils import boot_ci, paired
SPLIT = __import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "test"
starts = test_episodes(SPLIT); REP = 10          # 7 doan/ngay x 10 lan lap nhieu mang/CPU = 70 episode ghep cap
def run(pol):
    rows = []
    for r in range(REP):
        for j, st in enumerate(starts):
            env = lambda st=st: TraceEnv(SPLIT, episode_len=144, start=st)
            out = run_episodes(pol, env, n=1, seed=1000 * r + j)[0]; out["chunk"] = j; out["rep"] = r; rows.append(out)
    return pd.DataFrame(rows)
res = {}
for f in sorted(glob.glob("models/dqn_trace_seed*.zip")):
    sd = f.split("seed")[1].split(".")[0]; res[f"DQN trace seed {sd}"] = run(SB3DQN(DQN.load(f, device="cpu"), sd))
for f in sorted(glob.glob("models/dqn_sim_seed*.zip")):
    sd = f.split("seed")[1].split(".")[0]; res[f"DQN sim seed {sd}"] = run(SB3DQN(DQN.load(f, device="cpu"), sd))
for p in [OnnxDQN("models/dqn_caeco_thesis.onnx", "DQN-CAECO (thesis model)"), RuleThesis()] + [RuleCooldown(c) for c in (10, 20, 30)] + [TUNED]:
    res[p.name] = run(p)
rows = []
for k, df in res.items():
    rows.append(dict(policy=k, reward=df.reward.mean(), reward_sd=df.reward.std(), cloud_calls=df.cloud_calls.mean(), duplicate=df.duplicate.mean(),
                     danger_missed=df.danger_missed.sum(), danger_steps=df.danger_steps.sum(), p0_in_warning=df.p0_in_warning.sum() / max(df.warn_steps.sum(), 1) * 100))
T = pd.DataFrame(rows); T.to_csv(f"results/A1_trace_{SPLIT}_table.csv", index=False)
print(f"== Trace-driven, tap {SPLIT}: {len(starts)} doan 144 buoc x {REP} lan = {len(starts)*REP} episode (chi so trung binh moi episode)")
print(T.round(1).to_string(index=False))
for grp in ["DQN trace seed", "DQN sim seed"]:
    dq = [res[k] for k in res if k.startswith(grp)]
    if not dq: continue
    ps = np.array([d.reward.mean() for d in dq]); ep = np.mean([d.reward.values for d in dq], 0)
    print(f"\n{grp[:-5]} ({len(dq)} seed): reward {ps.mean():.1f} +- {ps.std(ddof=1):.1f}, CI95 {boot_ci(ep).round(1)}, cloud calls/ep {np.mean([d.cloud_calls.mean() for d in dq]):.1f}, danger missed {sum(d.danger_missed.sum() for d in dq)}")
    out = []
    for b in [RuleThesis().name] + [RuleCooldown(c).name for c in (10, 20, 30)] + [TUNED.name]:
        for m in ["reward", "cloud_calls", "duplicate"]:
            a = np.mean([d[m].values for d in dq], 0); md, lo, hi, p = paired(a, res[b][m].values)
            out.append(dict(model=grp[:-5], baseline=b, metric=m, diff=md, ci_lo=lo, ci_hi=hi, p_wilcoxon=p))
    S = pd.DataFrame(out); S.to_csv(f"results/A6_trace_{SPLIT}_{grp.split()[1]}.csv", index=False); print(S.round(3).to_string(index=False))
