"""Huan luyen DQN-CAECO co xet mang (co chi phi mang) tren du lieu trace, kich ban mang 'mixed'. Dung: python train_net.py <seed> [steps]"""
import sys, os, torch
torch.set_num_threads(1)
from stable_baselines3 import DQN
from env_net import make
seed = int(sys.argv[1]); steps = int(sys.argv[2]) if len(sys.argv) > 2 else 300_000
env = make("trace", "mixed", split="train")
m = DQN("MlpPolicy", env, learning_rate=5e-4, buffer_size=100_000, learning_starts=2_000, batch_size=128, gamma=0.95,
        target_update_interval=1_000, exploration_fraction=0.4, exploration_final_eps=0.05,
        policy_kwargs=dict(net_arch=[128, 128]), seed=seed, device="cpu", verbose=0)
m.learn(total_timesteps=steps); os.makedirs("models", exist_ok=True); m.save(f"models/dqn_net_seed{seed}"); print("done net", seed)
