from policies import RuleCooldown
class RuleNetAware(RuleCooldown):
    """Baseline manh hon: rule da do tham so + bo qua goi Cloud (P1/P2) khi mang khong san sang (va P2 khi mang kem/khong on dinh)."""
    def __init__(self, C=10, K=3, H=1): super().__init__(C, K, H); self.name = f"Rule downgrade on weak network (C{C},K{K},H{H})"
    def __call__(self, s):
        a = super().__call__(s); net = s[2]
        if a in (1, 2) and net >= 0.99: return 0
        if a == 2 and net >= 0.5: return 1
        return a
class RuleSkipOutage(RuleCooldown):
    """Rule da do tham so + chi bo qua P1/P2 khi Cloud khong phan hoi (mang = unavailable)."""
    def __init__(self, C=10, K=3, H=1): super().__init__(C, K, H); self.name = "Rule + skip when Cloud unavailable"
    def __call__(self, s):
        a = super().__call__(s)
        return 0 if (a in (1, 2) and s[2] >= 0.99) else a

class RuleNet(RuleCooldown):
    """Ho rule co xet mang dung de do tham so: skip=True bo qua P1/P2 khi Cloud unavailable;
    down = nguong mang (0.5 hoac 0.75) tu do tro len thi ha P2 xuong P1 (None = khong ha)."""
    def __init__(self, C=10, K=3, H=1, skip=False, down=None):
        super().__init__(C, K, H); self.skip, self.down = skip, down
        self.name = f"Rule C{C} K{K} H{H} skip{int(skip)} down{down}"
    def __call__(self, s):
        a = super().__call__(s); net = s[2]
        if self.skip and a in (1, 2) and net >= 0.99: return 0
        if self.down is not None and a == 2 and net >= self.down: return 1
        return a
