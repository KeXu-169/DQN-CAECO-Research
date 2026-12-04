# Ve lai Hinh 13 bang DU LIEU DO THAT tren Raspberry Pi 5 (seed lich mang 101, 24/07 16:20-23:10, 42 buoc)
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Arial"], "font.size": 11})
C = dict(net="#1B4F8C", rule="#E0A526")
def clean(ax):
    ax.spines[["top", "right"]].set_visible(False); ax.yaxis.grid(True, color="#ececec"); ax.set_axisbelow(True)

SRC = "../hw_raw_data/pi_outage_steps_s101.csv"
O = pd.read_csv(SRC)
lv = {"good": 0, "moderate": 1, "poor": 2, "unstable": 3, "unavailable": 4}
lc = ["#55A868", "#9CCB86", "#E0A526", "#E07B26", "#C0444A"]
fig, ax = plt.subplots(2, 1, figsize=(13, 5.6), sharex=True, gridspec_kw={"height_ratios": [1, 3.2]})
q = O[O.policy == "DQN-CAECO"]
for k, n_ in zip(q.step, q.net_true): ax[0].axvspan(k - 0.5, k + 0.5, color=lc[lv[n_]], lw=0)
ax[0].set_yticks([]); ax[0].set_title("Real, measured network schedule to Cloud (tc netem) and real Cloud calls, Raspberry Pi 5", fontsize=12)
ax[0].legend(handles=[Patch(color=c, label=l) for l, c in zip(["Good", "Moderate", "Poor", "Unstable", "Unavailable"], lc)], ncol=5, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.05), frameon=False)
for p, l, c in [("DQN-CAECO", "DQN-CAECO (network-aware)", C["net"]), ("Rule C10 K3 H1", "Best tuned rule", C["rule"])]:
    q = O[O.policy == p]; ax[1].plot(q.step, q.latency_s.cumsum(), color=c, lw=2, label=l)
    f = q[(q.ok == 0)]; ax[1].scatter(f.step, q.latency_s.cumsum()[f.index], color=c, marker="x", s=40, zorder=3)
ax[1].set_xlim(-0.5, 41.5); ax[1].set_ylabel("Cumulative time waiting for Cloud (s), measured"); ax[1].set_xlabel("Cycle (10-min step) on the real high-risk window, 24 July 16:20-23:10")
ax[1].text(0.01, 0.95, "× = failed call", transform=ax[1].transAxes, va="top", fontsize=9.5); ax[1].legend(loc="upper left", bbox_to_anchor=(0, 0.88)); clean(ax[1])
plt.tight_layout()
OUT = "figures"  # ghi truc tiep vao analysis_code/figures (roi copy sang manuscript_builder/figures_architecture neu can)
plt.savefig(f"{OUT}/fig12_A4_real_outage_pi_HW.svg"); plt.savefig(f"{OUT}/fig12_A4_real_outage_pi_HW.png", dpi=110)
print("saved fig12_A4_real_outage_pi_HW (that, seed101)")
