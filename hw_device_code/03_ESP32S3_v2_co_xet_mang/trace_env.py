"""A1 - Moi truong trace-driven: nguy co cua cay lay tu chuoi du lieu that theo dung thu tu thoi gian.
Reward giong het luan van (ke thua CAECOEnv). Mang/CPU/RAM sinh theo kich ban co kiem soat (du lieu lich su khong co)."""
import numpy as np
from env import CAECOEnv

TR = np.load(__import__("os").path.join(__import__("os").path.dirname(__file__), "trace_steps.npz"))
NET = {"default": [0.7, 0.2, 0.1]}
SPLITS = {"train": [0], "val": [1], "test": [2], "trainval": [0, 1]}

class TraceEnv(CAECOEnv):
    def __init__(self, split="train", episode_len=500, start=None, net_probs=None, cpu=(0.2, 0.8), ram=(0.2, 0.7)):
        super().__init__()
        self.idx = np.where(np.isin(TR["split"], SPLITS[split]))[0]
        self.L, self.fixed_start = episode_len, start
        self.net_p = net_probs or NET["default"]; self.cpu, self.ram = cpu, ram
    def _load(self, k):
        i = self.idx[k]; self._risk_level = int(TR["risk"][i]); self._severity = float(TR["sev"][i])
        self._consecutive_warn = 0 if self._risk_level == 0 else min(self._consecutive_warn + 1, int(self.MAX_CONSEC))
        r = self.np_random
        self._network_status = int(r.choice([0, 1, 2], p=self.net_p))
        self._cpu_usage = float(r.uniform(*self.cpu)); self._ram_usage = float(r.uniform(*self.ram))
        self._state = self._build_state()
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        n = len(self.idx)
        self.k = self.fixed_start if self.fixed_start is not None else int(self.np_random.integers(0, n - 50))
        self.k_end = min(n - 1, self.k + self.L)
        self._consecutive_warn = 0; self._ai_cooldown_min = 120.0
        self._load(self.k)
        return self._state.copy(), {}
    def _sample_next_state(self):
        self.k += 1
        if self.k <= self.k_end:
            gap = TR["seg"][self.idx[self.k]] != TR["seg"][self.idx[self.k - 1]]
            if gap: self._consecutive_warn = 0; self._ai_cooldown_min = 120.0   # mat du lieu: bat dau lai nhu Edge khoi dong
            self._load(self.k)
    def step(self, a):
        s, r, te, tr, info = super().step(a)
        return s, r, te, tr or self.k >= self.k_end, info

def test_episodes(split="test", length=144):
    """Cac doan 144 buoc (1 ngay) khong chong lan tren tap test - dung chung cho moi chinh sach (paired)."""
    n = int(np.isin(TR["split"], SPLITS[split]).sum())
    return [s for s in range(0, n - 20, length)]
