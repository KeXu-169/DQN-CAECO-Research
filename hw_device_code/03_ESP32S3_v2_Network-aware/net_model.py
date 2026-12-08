"""A4 - Mo hinh mang dong (Markov) 5 muc. Thoi gian phan hoi P1/P2 hieu chinh theo so do that tren Raspberry Pi 5 (tc netem):
 trung vi va p95 cua tung muc, phan phoi log-normal. Muc unavailable: that bai sau timeout (P1 10 s, P2 60 s)."""
import numpy as np
LEVELS = ["good", "moderate", "poor", "unstable", "unavailable"]
STATE_VAL = [0.0, 0.25, 0.5, 0.75, 1.0]                  # gia tri dua vao trang thai DQN
LAT_MS = [(10, 30), (50, 100), (150, 300), (30, 600), (None, None)]
LOSS = [(0, 1), (1, 3), (3, 5), (5, 10), (100, 100)]
TIMEOUT_S = 10.0
SCEN = {   # ma tran chuyen trang thai moi buoc 10 phut
    "good":        dict(start=0, P=None, fixed=0),
    "moderate":    dict(start=1, P=None, fixed=1),
    "poor":        dict(start=2, P=None, fixed=2),
    "unstable":    dict(start=3, P=np.array([[.5,.2,.1,.2,0],[.2,.4,.2,.2,0],[.1,.2,.4,.3,0],[.2,.2,.2,.4,0],[0,0,0,0,1]]), fixed=None),
    "outage":      dict(start=0, P=np.array([[.95,.02,.01,.01,.01],[.05,.9,.02,.02,.01],[.02,.05,.88,.03,.02],[.02,.02,.03,.9,.03],[.06,0,0,0,.94]]), fixed=None),
    "mixed":       dict(start=0, P=np.array([[.9,.04,.02,.02,.02],[.06,.86,.04,.02,.02],[.03,.05,.86,.03,.03],[.04,.03,.03,.86,.04],[.05,.02,.01,.02,.9]]), fixed=None),
}
# So do that (giay): trung vi, p95 cho good, moderate, poor, unstable
P1_MED = [0.15, 0.30, 0.58, 0.82]; P1_P95 = [0.18, 0.48, 1.12, 1.70]
P2_MED = [23.0, 24.4, 24.7, 24.7]; P2_P95 = [25.0, 25.8, 25.9, 26.2]
TIMEOUT_P1, TIMEOUT_P2 = 10.0, 60.0
class Network:
    def __init__(self, rng, scenario="mixed"): self.r = rng; self.s = SCEN[scenario]; self.lv = self.s["start"]
    def step(self):
        if self.s["fixed"] is not None: self.lv = self.s["fixed"]
        else: self.lv = int(self.r.choice(5, p=self.s["P"][self.lv]))
        return self.lv
    def call(self, heavy=False):
        """Mo phong 1 loi goi Cloud. Tra ve (thanh cong, do tre giay)."""
        if self.lv == 4: return False, (TIMEOUT_P2 if heavy else TIMEOUT_P1)
        med, p95 = (P2_MED, P2_P95) if heavy else (P1_MED, P1_P95)
        sig = np.log(p95[self.lv] / med[self.lv]) / 1.645
        return True, float(min(med[self.lv] * np.exp(self.r.normal(0, sig)), TIMEOUT_P2 if heavy else TIMEOUT_P1))
