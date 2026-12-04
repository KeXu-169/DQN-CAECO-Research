"""Doc tham so rule tot nhat da do tren train + validation (tune_rule_cv.py)."""
import pandas as pd
from policies import RuleCooldown
from policies_net import RuleNet
def tuned_trace():
    r = pd.read_csv("results/A2_rule_cv_trace.csv").iloc[0]; p = RuleCooldown(int(r.C), int(r.K), int(r.H))
    p.name = f"Tuned rule (C{int(r.C)} K{int(r.K)} H{int(r.H)})"; return p
def tuned_net():
    r = pd.read_csv("results/A2_rule_cv_net.csv").iloc[0]; down = None if pd.isna(r.down) else float(r.down)
    p = RuleNet(int(r.C), int(r.K), int(r.H), bool(r.skip), down); p.name = "Best network-aware rule"; return p
