"""Huan luyen DQN-CAECO voi nhieu seed (cau hinh giong luan van). Dung: python train_seeds.py <env:sim|trace> <seed> [steps]"""
import sys, os, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
envname, seed = sys.argv[1], int(sys.argv[2]); steps = int(sys.argv[3]) if len(sys.argv) > 3 else 300_000
if envname == "sim":
    from env import CAECOEnv; env = CAECOEnv()
else:
    from trace_env import TraceEnv; env = TraceEnv(split="train")
m = DQN("MlpPolicy", env, learning_rate=5e-4, buffer_size=100_000, learning_starts=2_000, batch_size=128, gamma=0.95,
        target_update_interval=1_000, exploration_fraction=0.4, exploration_final_eps=0.05,
        policy_kwargs=dict(net_arch=[128, 128]), seed=seed, device="cpu", verbose=0)
m.learn(total_timesteps=steps)
os.makedirs("models", exist_ok=True); m.save(f"models/dqn_{envname}_seed{seed}"); print("done", envname, seed)
