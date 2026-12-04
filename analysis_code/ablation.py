"""B1 ablation (DQN co xet mang, trace, kich ban mixed): bo tung bien trang thai (gan hang so 0) khi huan luyen va danh gia.
B2 do nhay reward: thay doi he so phat. Dung:
  python ablation.py train <tag> <seed>     tag: full | no0..no6 | rw_<ten>
  python ablation.py eval"""
import sys, glob, os, numpy as np, pandas as pd, torch, gymnasium as gym
torch.set_num_threads(1)
from stable_baselines3 import DQN
import env_net
from env_net import make
from trace_env import test_episodes
NAMES = ["risk", "severity", "network", "cpu", "ram", "cooldown", "consec"]
RW = {"rw_fail5": dict(FAIL_PEN=-5.0), "rw_fail30": dict(FAIL_PEN=-30.0), "rw_lat0": dict(LAT_W=0.0), "rw_lat05": dict(LAT_W=0.5)}
class Mask(gym.ObservationWrapper):
    def __init__(self, env, idx): super().__init__(env); self.idx = idx
    def observation(self, o):
        o = o.copy()
        if self.idx is not None: o[self.idx] = 0.0
        return o
def build(tag, split="train", **kw):
    for k, v in RW.get(tag, {}).items(): setattr(env_net, k, v)
    idx = int(tag[2:]) if tag.startswith("no") else None
    return Mask(make("trace", "mixed", split=split, **kw), idx), idx
if sys.argv[1] == "train":
    tag, seed = sys.argv[2], int(sys.argv[3]); env, _ = build(tag)
    m = DQN("MlpPolicy", env, learning_rate=5e-4, buffer_size=100_000, learning_starts=2_000, batch_size=128, gamma=0.95,
            target_update_interval=1_000, exploration_fraction=0.4, exploration_final_eps=0.05, policy_kwargs=dict(net_arch=[128, 128]),
            seed=seed, device="cpu", verbose=0)
    m.learn(300_000); os.makedirs("models/abl", exist_ok=True); m.save(f"models/abl/{tag}_seed{seed}"); print("done", tag, seed, flush=True)
else:
    rows = []
    for f in sorted(glob.glob("models/abl/*.zip")):
        tag, seed = os.path.basename(f)[:-4].rsplit("_seed", 1); m = DQN.load(f, device="cpu")
        for k, v in dict(FAIL_PEN=-15.0, LAT_W=0.2).items(): setattr(env_net, k, v)   # danh gia luon bang reward co chi phi mang
        for r in range(10):
            for j, st in enumerate(test_episodes("test")):
                idx = int(tag[2:]) if tag.startswith("no") else None
                env = Mask(make("trace", "mixed", split="test", episode_len=144, start=st), idx)
                s, _ = env.reset(seed=1000 * r + j); done = False; R = calls = fail = dm = 0
                while not done:
                    a = int(m.predict(s, deterministic=True)[0]); dm += (round(s[0] * 2) == 2 and a == 0) if idx != 0 else 0
                    s, rew, te, tr, info = env.step(a); R += rew; done = te or tr
                    if a in (1, 2): calls += 1; fail += (not info["call_ok"])
                rows.append(dict(tag=tag, seed=seed, reward=R, calls=calls, failed=fail))
    D = pd.DataFrame(rows); D.to_csv("results/B1B2_raw.csv", index=False)
    T = D.groupby(["tag", "seed"]).mean(numeric_only=True).groupby("tag").agg(reward=("reward", "mean"), reward_sd=("reward", "std"), calls=("calls", "mean"), failed=("failed", "mean"))
    T.index = [t if not t.startswith("no") else f"without {NAMES[int(t[2:])]}" for t in T.index]
    T.to_csv("results/B1B2_table.csv"); print(T.round(1).to_string())
