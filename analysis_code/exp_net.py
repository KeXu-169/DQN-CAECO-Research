"""A4 + A5 - danh gia theo kich ban mang va tai Edge tren tap TEST (trace), reward co chi phi mang."""
import glob, numpy as np, pandas as pd, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
from env_net import make
from trace_env import test_episodes
from policies import RuleCooldown, SB3DQN
from policies_net import RuleNetAware, RuleSkipOutage
from stats_utils import boot_ci, paired
from tuned import tuned_trace, tuned_net
starts = test_episodes("test"); REP = 10
def run(pol, scenario, load):
    rows = []
    for r in range(REP):
        for j, st in enumerate(starts):
            env = make("trace", scenario, load=load, split="test", episode_len=144, start=st)
            s, _ = env.reset(seed=1000 * r + j); pol.reset(); done = False
            R = calls = fail = lat = dm = ok_calls = 0
            while not done:
                a = pol(s); risk = round(s[0] * 2)
                if risk == 2 and a == 0: dm += 1
                s, rew, te, tr, info = env.step(a); R += rew; done = te or tr
                if a in (1, 2): calls += 1; fail += (not info["call_ok"]); lat += info["latency"]; ok_calls += info["call_ok"]
            rows.append(dict(reward=R, calls=calls, failed=fail, ok_calls=ok_calls, latency=lat, danger_missed=dm))
    return pd.DataFrame(rows)
pols = {}
for f in sorted(glob.glob("models/dqn_net_seed*.zip")): pols["DQN-CAECO network-aware seed " + f.split("seed")[1][0]] = SB3DQN(DQN.load(f, device="cpu"), "net")
for f in sorted(glob.glob("models/dqn_trace_seed*.zip")): pols["DQN network-unaware seed " + f.split("seed")[1][0]] = SB3DQN(DQN.load(f, device="cpu"), "t")
tr = tuned_trace(); pols["Tuned rule"] = tr; pols["Rule downgrade weak net"] = RuleNetAware(tr.C, tr.K, tr.H); pols["Rule skip-outage"] = RuleSkipOutage(tr.C, tr.K, tr.H)
# do tren train+val: them skip/down khong tot hon rule thuong (results/A2_rule_cv_net.csv) nen dung chung Tuned rule
scen = [("good", (0.2, 0.8)), ("moderate", (0.2, 0.8)), ("poor", (0.2, 0.8)), ("unstable", (0.2, 0.8)), ("outage", (0.2, 0.8)),
        ("mixed", (0.1, 0.4)), ("mixed", (0.7, 0.98))]
out = []; per = {}
for sc, ld in scen:
    tag = f"{sc} | load {ld[0]}-{ld[1]}"
    for k, p in pols.items():
        d = run(p, sc, ld); per[(tag, k)] = d
        out.append(dict(scenario=tag, policy=k, reward=d.reward.mean(), calls=d.calls.mean(), failed=d.failed.mean(), ok_calls=d.ok_calls.mean(),
                        latency_s=d.latency.mean(), danger_missed=d.danger_missed.sum()))
    print("xong", tag, flush=True)
T = pd.DataFrame(out); T.to_csv("results/A4A5_net_raw.csv", index=False)
def agg(prefix):
    return T[T.policy.str.startswith(prefix)].groupby("scenario").agg(reward=("reward", "mean"), reward_sd_seed=("reward", "std"), calls=("calls", "mean"),
            failed=("failed", "mean"), ok_calls=("ok_calls", "mean"), latency_s=("latency_s", "mean"), danger_missed=("danger_missed", "sum"))
S = pd.concat({"DQN-CAECO network-aware": agg("DQN-CAECO network-aware"), "DQN network-unaware": agg("DQN network-unaware"), "Tuned rule": agg("Tuned rule"), "Rule downgrade weak net": agg("Rule downgrade weak net"), "Rule skip-outage": agg("Rule skip-outage")})
S.to_csv("results/A4A5_net_table.csv"); print(S.round(1).to_string())
st = []
for sc, ld in scen:
    tag = f"{sc} | load {ld[0]}-{ld[1]}"
    dn = np.mean([per[(tag, k)].reward.values for k in pols if k.startswith("DQN-CAECO network-aware")], 0)
    for b in ["Tuned rule", "Rule downgrade weak net", "Rule skip-outage"]:
        md, lo, hi, p = paired(dn, per[(tag, b)].reward.values); st.append(dict(scenario=tag, vs=b, diff=md, ci_lo=lo, ci_hi=hi, p=p))
P = pd.DataFrame(st); P.to_csv("results/A6_net_stats.csv", index=False); print(P.round(3).to_string(index=False))
