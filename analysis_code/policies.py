"""Baseline policies (stateful) dung chung cho moi thuc nghiem."""
import numpy as np, onnxruntime as ort

class RuleThesis:
    """Rule-based trong luan van: khong cooldown."""
    name = "Rule-based (thesis)"
    def reset(self): pass
    def __call__(self, s):
        risk = round(s[0] * 2); consec = s[6]
        if risk == 2: return 3
        if risk == 1: return 2 if consec > 0.15 else 1
        return 0

class RuleCooldown:
    """Strong rule-based: cooldown C phut + hysteresis.
    - Danger luon P3 (khong bao gio bo qua khan cap).
    - Warning: neu lan goi Cloud gan nhat < C phut -> P0; nguoc lai P1 (moi) / P2 (keo dai).
    - Hysteresis: da vao muc 'keo dai' thi giu den khi gap H chu ky Normal lien tiep."""
    def __init__(self, cooldown_min=20, escalate_after=4, release_after=2):
        self.C, self.K, self.H = cooldown_min, escalate_after, release_after
        self.name = f"Rule + cooldown {cooldown_min} min + hysteresis"
    def reset(self): self.escalated = False; self.normal_run = 0; self.warn_run = 0
    def __call__(self, s):
        risk = round(s[0] * 2); since = s[5] * 120.0
        if risk == 0:
            self.normal_run += 1; self.warn_run = 0
            if self.normal_run >= self.H: self.escalated = False
            return 0
        self.normal_run = 0; self.warn_run += 1
        if self.warn_run >= self.K: self.escalated = True
        if risk == 2: return 3
        if since < self.C: return 0
        return 2 if self.escalated else 1

class OnnxDQN:
    def __init__(self, path, name):
        self.sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"]); self.inp = self.sess.get_inputs()[0].name; self.name = name
    def reset(self): pass
    def __call__(self, s): return int(np.argmax(self.sess.run(None, {self.inp: np.asarray(s, np.float32)[None]})[0]))

class SB3DQN:
    def __init__(self, model, name): self.m = model; self.name = name
    def reset(self): pass
    def __call__(self, s): return int(self.m.predict(s, deterministic=True)[0])
