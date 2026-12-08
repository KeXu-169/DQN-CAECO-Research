"""Moi truong co xet mang: giu nguyen reward luan van, them chi phi mang khi goi Cloud (that bai, do tre) va tai Edge.
Dung chung cho mo phong va trace (base='sim' | 'trace')."""
import numpy as np
from env import CAECOEnv
from trace_env import TraceEnv
from net_model import Network, STATE_VAL
FAIL_PEN = -15.0; LAT_W = 0.2; LOAD_W = 5.0
def make(base="sim", scenario="mixed", load=(0.2, 0.8), **kw):
    Parent = CAECOEnv if base == "sim" else TraceEnv
    class NetEnv(Parent):
        def reset(self, seed=None, options=None):
            s, info = super().reset(seed=seed, options=options)
            self.net = Network(self.np_random, scenario); self.net.step(); self._apply(); return self._state.copy(), info
        def _apply(self):
            self._cpu_usage = float(self.np_random.uniform(*load)); self._ram_usage = float(np.clip(self._cpu_usage * 0.8 + self.np_random.normal(0, .05), 0, 1))
            st = self._build_state(); st[2] = STATE_VAL[self.net.lv]; self._state = st
        def _build_state(self):
            st = super()._build_state()
            if hasattr(self, "net"): st[2] = STATE_VAL[self.net.lv]
            return st
        def step(self, a):
            cd_before = self._ai_cooldown_min; cpu = self._cpu_usage
            ok, lat = True, 0.0
            if a in (1, 2): ok, lat = self.net.call(heavy=(a == 2))
            s, r, te, tr, info = super().step(a)
            if a in (1, 2):
                if not ok:      # loi goi that bai: khong co du bao/phan tich, khong tinh la da goi
                    r = min(r, 0.0) + FAIL_PEN; self._ai_cooldown_min = min(cd_before + 10.0, self.MAX_COOLDOWN)
                r -= LAT_W * lat
                if cpu > 0.85: r -= LOAD_W                   # Edge qua tai: dong goi/nhan ket qua Cloud ton them tai
            info.update(net=self.net.lv, call_ok=ok, latency=lat)
            self.net.step(); self._apply()
            return self._state.copy(), float(r), te, tr, info
    return NetEnv(**kw) if base == "trace" else NetEnv()
