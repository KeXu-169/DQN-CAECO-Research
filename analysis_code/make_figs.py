# Ve tat ca hinh cho bao cao thuc nghiem bo sung (SVG + PNG, chu tieng Anh)
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from datetime import datetime, timedelta
plt.rcParams.update({"svg.fonttype": "none", "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Arial"], "font.size": 11})
C = dict(net="#1B4F8C", dqn="#2F6DB5", unaware="#8E9AA8", sim="#A9B4C2", rule="#E0A526", cd="#C98A14", base="#C0444A", grn="#55A868", pur="#7E57B4")
def clean(ax):
    ax.spines[["top", "right"]].set_visible(False); ax.yaxis.grid(True, color="#ececec"); ax.set_axisbelow(True)
def save(name):
    plt.tight_layout(); plt.savefig(f"figures/{name}.svg"); plt.savefig(f"figures/{name}.png", dpi=110); plt.close()

# Hinh 1 - A1: chuoi trang thai rui ro theo thoi gian va cach chia train/val/test
d = np.load("trace_steps.npz"); t = [datetime(1970, 1, 1) + timedelta(hours=7, seconds=int(x)) for x in d["t"]]
split_range = {}
for s in (0, 1, 2):
    idx = np.where(d["split"] == s)[0]
    split_range[s] = (t[idx[0]], t[idx[-1]])
lbl = {0: f"Train, synthetic ({split_range[0][0]:%b %d}–{split_range[0][1]:%b %d})",
       1: f"Validation, real ({split_range[1][0]:%b %d}–{split_range[1][1]:%b %d})",
       2: f"Test, real ({split_range[2][0]:%b %d}–{split_range[2][1]:%b %d})"}
fig, ax = plt.subplots(figsize=(13, 3.4))
for s, c in [(0, "#E8F0FA"), (1, "#FDF3DC"), (2, "#F9E3E4")]:
    ax.axvspan(split_range[s][0], split_range[s][1], color=c, label=lbl[s])
ax.scatter(t, d["risk"], s=3, c=[["#55A868", "#E0A526", "#C0444A"][r] for r in d["risk"]])
ax.set_yticks([0, 1, 2]); ax.set_yticklabels(["Normal", "Warning", "Danger"]); ax.set_ylim(-0.5, 2.5)
ax.set_title(f"Risk level from GRU on real 10-minute windows ({len(d['t'])} steps, chronological split)", fontsize=12)
ax.legend(loc="upper left", ncol=3, fontsize=9.5, framealpha=1); ax.spines[["top", "right"]].set_visible(False)
save("fig01_A1_trace_split")

# Hinh 2 - A1: ket qua tren tap test
T = pd.read_csv("results/A1_trace_test_table.csv")
grp = {"DQN trained on real data (10 seeds)": T[T.policy.str.startswith("DQN trace")], "DQN trained on simulator (10 seeds)": T[T.policy.str.startswith("DQN sim")],
       "DQN-CAECO thesis model": T[T.policy.str.startswith("DQN-CAECO (thesis")], "Best tuned rule (C10 K3 H1)": T[T.policy.str.startswith("Tuned")],
       "Rule + cooldown 20 min": T[T.policy.str.contains("cooldown 20")], "Rule + cooldown 30 min": T[T.policy.str.contains("cooldown 30")],
       "Rule-based (thesis)": T[T.policy == "Rule-based (thesis)"]}
names = list(grp); m = [g.reward.mean() for g in grp.values()]; sd = [g.reward.std() if len(g) > 1 else 0 for g in grp.values()]
cols = [C["dqn"], C["sim"], C["unaware"], C["rule"], C["cd"], C["cd"], C["base"]]
fig, ax = plt.subplots(1, 2, figsize=(14, 4.8))
ax[0].barh(names[::-1], m[::-1], xerr=sd[::-1], color=cols[::-1], capsize=4)
for i, (v, e) in enumerate(zip(m[::-1], sd[::-1])): ax[0].text(max(v, 0) + e + 50, i, f"{v:.0f}", va="center")
ax[0].axvline(0, color="#888", lw=0.8); ax[0].set_xlim(-300, 3300)
ax[0].set_xlabel("Mean reward per 1-day test episode"); ax[0].set_title("(a) Reward on test period", fontsize=12); ax[0].spines[["top", "right"]].set_visible(False)
calls = [g.cloud_calls.mean() for g in grp.values()]; dup = [g.duplicate.mean() for g in grp.values()]; x = np.arange(len(names))
ax[1].bar(x - 0.2, calls, 0.4, color=C["dqn"], label="Cloud calls"); ax[1].bar(x + 0.2, dup, 0.4, color=C["base"], label="Repeated alerts")
ax[1].set_xticks(x); ax[1].set_xticklabels(["DQN\nreal data", "DQN\nsimulator", "Thesis\nmodel", "Best\nrule", "Rule\nCD 20", "Rule\nCD 30", "Rule\n(thesis)"], fontsize=9.5)
ax[1].set_ylabel("Per episode"); ax[1].legend(); ax[1].set_title("(b) Cloud usage", fontsize=12); clean(ax[1])
save("fig02_A1_trace_result")

# Hinh 3 - A2: do nhay cooldown
fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
for a, f, ttl in [(ax[0], "sim", "(a) Original simulator"), (ax[1], "trace", "(b) Real data, train + validation periods")]:
    g = pd.read_csv(f"results/A2_rule_grid_sim.csv" if f == "sim" else "results/A2_rule_cv_trace.csv"); g = g[g.H == 1]
    for k, c in zip([1, 2, 3, 4, 5], ["#C9D6E8", "#93AFD3", C["dqn"], "#5C7FA8", "#2B3F5C"]):
        q = g[g.K == k].sort_values("C"); a.plot(q.C, q.reward, "-o", color=c, label=f"Escalate after {k} warning" + ("s" if k > 1 else ""))
    a.set_xticks([0, 10, 20, 30]); a.set_xlabel("Cooldown (minutes)"); a.set_ylabel("Mean reward"); a.set_title(ttl, fontsize=12); clean(a)
ax[0].legend(fontsize=9); ax[1].annotate("selected: 10 min, 3 warnings", xy=(10, 2188), xytext=(16, 1850), arrowprops=dict(arrowstyle="->", color="#555"), fontsize=9.5)
save("fig03_A2_cooldown")

# Hinh 4 - A3: nhieu seed
S = pd.read_csv("results/A2A3_sim_table.csv"); s_sim = S[S.policy.str.startswith("DQN seed")].reward.values
s_tr = T[T.policy.str.startswith("DQN trace")].reward.values; s_si = T[T.policy.str.startswith("DQN sim")].reward.values
fig, ax = plt.subplots(1, 2, figsize=(13, 4))
n = len(s_sim); ax[0].bar(range(n), s_sim, color=C["dqn"]); ax[0].axhline(S[S.policy == "Rule-based (thesis)"].reward.item(), color=C["base"], ls="--", label="Rule-based (thesis)")
ax[0].axhline(S[S.policy.str.contains("cooldown 10")].reward.item(), color=C["rule"], ls="--", label="Rule + cooldown 10 min")
thesis_sim_reward = S[S.policy == "DQN-CAECO (thesis model)"].reward.item()
ax[0].axhline(thesis_sim_reward, color=C["grn"], ls="-", lw=1.5, label=f"DQN-CAECO thesis model ({thesis_sim_reward:.0f})")
for i, v in enumerate(s_sim): ax[0].text(i, v + 120, f"{v:.0f}", ha="center", fontsize=8, rotation=90)
ax[0].set_ylim(0, 11500); ax[0].set_xticks(range(n)); ax[0].set_xticklabels([str(i) for i in range(n)]); ax[0].set_xlabel("Seed"); ax[0].set_ylabel("Mean reward (200 episodes)")
ax[0].set_title(f"(a) Simulator: {s_sim.mean():.0f} ± {s_sim.std(ddof=1):.0f}", fontsize=12); ax[0].legend(fontsize=8.5, loc="lower center", framealpha=1); clean(ax[0])
x = np.arange(len(s_tr)); ax[1].bar(x - 0.2, s_tr, 0.4, color=C["dqn"], label="Trained on real data"); ax[1].bar(x + 0.2, s_si, 0.4, color=C["sim"], label="Trained on simulator")
ax[1].set_xticks(x); ax[1].set_xticklabels([str(i) for i in x]); ax[1].set_xlabel("Seed"); ax[1].set_ylabel("Mean reward (70 test episodes)")
ax[1].set_title(f"(b) Real-data test: {s_tr.mean():.0f} ± {s_tr.std(ddof=1):.0f} vs {s_si.mean():.0f} ± {s_si.std(ddof=1):.0f}", fontsize=12); ax[1].set_ylim(0, 3200); ax[1].legend(fontsize=9, ncol=2, loc="upper center"); clean(ax[1])
save("fig04_A3_seeds")

# Hinh 5 - A4: kich ban mang (mo phong tren du lieu that)
N = pd.read_csv("results/A4A5_net_table.csv").rename(columns={"Unnamed: 0": "policy"})
order = ["good | load 0.2-0.8", "moderate | load 0.2-0.8", "poor | load 0.2-0.8", "unstable | load 0.2-0.8", "outage | load 0.2-0.8", "mixed | load 0.1-0.4"]
lab = ["Good", "Moderate", "Poor", "Unstable", "Outage", "Mixed"]
P = [("DQN-CAECO network-aware", "DQN-CAECO (network-aware)", C["net"]), ("DQN network-unaware", "DQN (network-unaware)", C["unaware"]),
     ("Tuned rule", "Best tuned rule", C["rule"]), ("Rule skip-outage", "Rule + skip on outage", C["pur"])]
fig, ax = plt.subplots(2, 2, figsize=(14, 8.4)); ax = ax.ravel(); x = np.arange(len(order)); w = 0.2
for k, (p, l, c) in enumerate(P):
    q = N[N.policy == p].set_index("scenario").loc[order]
    for j, col in enumerate(["reward", "failed", "ok_calls", "latency_s"]): ax[j].bar(x + (k - 1.5) * w, q[col], w, color=c, label=l)
for a, ttl, y in [(ax[0], "(a) Reward", "Mean reward per episode"), (ax[1], "(b) Failed Cloud calls", "Per episode"), (ax[2], "(c) Successful Cloud calls", "Per episode"), (ax[3], "(d) Time spent waiting for Cloud", "Seconds per day")]:
    a.set_xticks(x); a.set_xticklabels(lab, fontsize=9.5); a.set_title(ttl, fontsize=12); a.set_ylabel(y); clean(a)
ax[0].set_ylim(1000, 2450); ax[2].set_ylim(15, 29); ax[1].legend(fontsize=9)
save("fig05_A4_network_sim")

# Hinh 6 - A4: do that tren Raspberry Pi 5 (tc netem)
R = pd.concat([pd.read_csv("results/pi_net_result.csv"), pd.read_csv("results/pi_bw_result.csv").query("scenario != 'good'")])
sc = ["good", "moderate", "poor", "unstable", "bw_1mbit", "bw_256kbit", "bw_64kbit_lossy"]
lb = ["Good", "Moderate\n75 ms\n2%", "Poor\n225 ms\n4%", "Unstable\n300±270 ms\n7.5%", "1 Mbit/s", "256 kbit/s", "64 kbit/s\n150 ms\n3%"]
p1 = R[R.call == "P1"].set_index("scenario").loc[sc]; p2 = R[R.call == "P2"].set_index("scenario").loc[sc]
fig, ax = plt.subplots(1, 2, figsize=(15, 4.6)); x = np.arange(len(sc))
ax[0].bar(x, p1.lat_med_s, 0.55, color=[C["dqn"]] * 4 + [C["grn"]] * 3, yerr=[np.zeros(len(sc)), p1.lat_p95_s - p1.lat_med_s], capsize=4)
for i, (m_, p_) in enumerate(zip(p1.lat_med_s, p1.lat_p95_s)): ax[0].text(i, p_ + 0.06, f"{m_:.2f}", ha="center", fontsize=9.5)
ax[0].set_ylabel("P1 response time (s), median + p95"); ax[0].set_title("(a) P1 – LSTM forecast (30 calls each)", fontsize=12)
ax[1].bar(x, p2.lat_med_s, 0.55, color=[C["dqn"]] * 4 + [C["grn"]] * 3, yerr=[np.zeros(len(sc)), p2.lat_p95_s - p2.lat_med_s], capsize=4)
for i, (m_, p_) in enumerate(zip(p2.lat_med_s, p2.lat_p95_s)): ax[1].text(i, p_ + 0.5, f"{m_:.1f}", ha="center", fontsize=9.5)
ax[1].set_ylabel("P2 response time (s), median + p95"); ax[1].set_title("(b) P2 – LLM answer (30 calls each)", fontsize=12); ax[1].set_ylim(0, 32)
for a in ax: a.set_xticks(x); a.set_xticklabels(lb, fontsize=8.8); clean(a)
ax[0].text(0.02, 0.97, "Cloud unavailable: 0% success,\nevery call waits for the timeout\n(10 s for P1, 60 s for P2)", transform=ax[0].transAxes, va="top", fontsize=9.5, bbox=dict(boxstyle="round", fc="#F4F6F8", ec="#bbb"))
save("fig06_A4_network_pi")

# Hinh 7 - A5: tai Edge
L = pd.read_csv("results/pi_load_result.csv"); fig, ax = plt.subplots(1, 2, figsize=(13, 4.4)); x = np.arange(len(L))
ax[0].bar(x - 0.2, L.gru_p95_ms, 0.4, color=C["grn"], label="GRU (p95)"); ax[0].bar(x + 0.2, L.dqn_p95_ms, 0.4, color=C["net"], label="DQN-CAECO (p95)")
for i in x: ax[0].text(i - 0.2, L.gru_p95_ms[i] + 0.02, f"{L.gru_p95_ms[i]:.2f}", ha="center", fontsize=9); ax[0].text(i + 0.2, L.dqn_p95_ms[i] + 0.02, f"{L.dqn_p95_ms[i]:.2f}", ha="center", fontsize=9)
ax[0].set_xticks(x); ax[0].set_xticklabels(["No background\nload", "CPU 50%", "CPU 100%", "CPU 100%\n+ RAM 70%"]); ax[0].set_ylabel("Inference time (ms)")
ax[0].legend(); ax[0].set_title("(a) Raspberry Pi 5 under stress-ng load", fontsize=12); clean(ax[0])
q = N[N.scenario.str.startswith("mixed")]; pp = [("DQN-CAECO network-aware", "DQN-CAECO\n(network-aware)"), ("Tuned rule", "Best tuned\nrule")]; x = np.arange(2)
for k, (sc_, lb_, c) in enumerate([("mixed | load 0.1-0.4", "Low Edge load (10–40%)", "#93AFD3"), ("mixed | load 0.7-0.98", "High Edge load (70–98%)", C["net"])]):
    v = [q[(q.policy == p) & (q.scenario == sc_)].reward.item() for p, _ in pp]; ax[1].bar(x + (k - 0.5) * 0.35, v, 0.35, color=c, label=lb_)
    for i, vv in enumerate(v): ax[1].text(i + (k - 0.5) * 0.35, vv + 15, f"{vv:.0f}", ha="center", fontsize=9.5)
ax[1].set_xticks(x); ax[1].set_xticklabels([l for _, l in pp]); ax[1].set_ylim(1500, 2000); ax[1].set_ylabel("Mean reward (mixed network)")
ax[1].set_title("(b) Simulated Edge load on real-data test", fontsize=12); ax[1].legend(fontsize=9); clean(ax[1])
save("fig07_A5_edge_load")

# Hinh 8 - A6: so sanh theo ngay (ket qua thong ke chinh)
DL = pd.read_csv("results/A6_day_level.csv"); DL = DL[DL.metric == "reward"].reset_index(drop=True)
lab8 = {"Real data (no network model)": "Real data\n(no network model)", "Network good": "Network good", "Network outage": "Network with\nperiodic outage", "Network mixed": "Network mixed"}
fig, ax = plt.subplots(figsize=(11, 4.6))
for i, r in DL.iterrows():
    dd = [float(x) for x in r.per_day.split()]; xs = i + np.linspace(-0.18, 0.18, 7)
    ax.scatter(xs, dd, color="#9BB3D3", s=28, zorder=2, label="Single test day" if i == 0 else None)
    ax.errorbar(i + 0.32, r["diff"], yerr=[[r["diff"] - r.ci_lo], [r.ci_hi - r["diff"]]], fmt="o", color=C["net"], capsize=5, zorder=3, label="Mean, 95% CI (hierarchical bootstrap)" if i == 0 else None)
    eq = sum(abs(x) < 1e-9 for x in dd); ax.text(i, max(max(dd), r.ci_hi) + 14, f"better {r.days_better}" + (f", equal {eq}/7" if eq else "") + f"\np = {r.p_exact:.3f}", ha="center", fontsize=9.5)
ax.axhline(0, color="#888", lw=0.8); ax.set_xticks(range(len(DL))); ax.set_xticklabels([lab8[s_] for s_ in DL.setting]); ax.set_ylim(-30, 350)
ax.set_ylabel("Reward difference per day\n(DQN − best tuned rule)"); ax.legend(loc="upper left", fontsize=9); clean(ax)
ax.set_title("Day-level paired comparison on the 7 test days (exact Wilcoxon test)", fontsize=12)
save("fig08_A6_stats")

# Hinh 9 - B1/B2
A = pd.read_csv("results/B1B2_table.csv", index_col=0)
abl = ["full", "without risk", "without severity", "without network", "without cpu", "without ram", "without cooldown", "without consec"]
abl_l = ["Full state", "w/o risk level", "w/o severity", "w/o network", "w/o CPU", "w/o RAM", "w/o time since\nlast call", "w/o consecutive\nwarnings"]
rw = {"full": "Default\n(fail −15, lat 0.2)", "rw_fail5": "Fail\npenalty −5", "rw_fail30": "Fail\npenalty −30", "rw_lat0": "Latency\nweight 0", "rw_lat05": "Latency\nweight 0.5"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.8)); q = A.loc[abl]
cols = [C["net"]] + [C["base"] if v < q.reward["full"] - 100 else C["unaware"] for v in q.reward[1:]]
ax[0].barh(abl_l, q.reward, xerr=q.reward_sd, color=cols, capsize=4); ax[0].invert_yaxis()
for i, (v, e) in enumerate(zip(q.reward, q.reward_sd)): ax[0].text(v + e + 40, i, f"{v:.0f}", va="center", fontsize=9.5)
ax[0].set_xlabel("Mean reward (mixed network, test period)"); ax[0].set_title("(a) State ablation (3 seeds)", fontsize=12); ax[0].spines[["top", "right"]].set_visible(False); ax[0].set_xlim(0, 2300)
r = A.loc[list(rw)]; x = np.arange(len(r))
ax[1].bar(x - 0.2, r.reward / 100, 0.4, color=C["net"], label="Reward (×100)"); ax[1].bar(x + 0.2, r.failed, 0.4, color=C["base"], label="Failed Cloud calls")
ax[1].set_xticks(x); ax[1].set_xticklabels([rw[k] for k in r.index], fontsize=9); ax[1].set_ylim(0, 25); ax[1].legend(loc="upper center", ncol=2); ax[1].set_title("(b) Reward sensitivity (3 seeds)", fontsize=12); clean(ax[1])
save("fig09_B1B2_ablation")

# Hinh 10 - B3/B6: Raspberry Pi 5 va ESP32-S3
fig, ax = plt.subplots(1, 2, figsize=(13, 4.2)); x = np.arange(2)
pi = [L.gru_med_ms[0], L.dqn_med_ms[0]]; esp = [101.5, 2.83]
ax[0].bar(x - 0.2, pi, 0.4, color=C["dqn"], label="Raspberry Pi 5 (ONNX Runtime)"); ax[0].bar(x + 0.2, esp, 0.4, color=C["cd"], label="ESP32-S3 (C code)")
for i in x: ax[0].text(i - 0.2, pi[i] * 1.25, f"{pi[i]:.2f} ms", ha="center", fontsize=9.5); ax[0].text(i + 0.2, esp[i] * 1.25, f"{esp[i]:.2f} ms", ha="center", fontsize=9.5)
ax[0].set_yscale("log"); ax[0].set_ylim(0.01, 1000); ax[0].set_xticks(x); ax[0].set_xticklabels(["GRU classifier", "DQN-CAECO"]); ax[0].set_ylabel("Inference time per call (ms, log scale)")
ax[0].legend(fontsize=9); ax[0].set_title("(a) Inference time", fontsize=12); clean(ax[0])
ax[1].barh(["ESP32-S3 heap", "Raspberry Pi 5 RAM"], [11.0, 12.9], color=[C["cd"], C["dqn"]]); ax[1].set_xlim(0, 100)
ax[1].text(12, 0, "41.7 of 377.4 KB (11%)", va="center", fontsize=9.5); ax[1].text(14, 1, "max 12.9% during 114 real cycles", va="center", fontsize=9.5)
ax[1].set_xlabel("Memory used (%)"); ax[1].set_title("(b) Memory use", fontsize=12); ax[1].spines[["top", "right"]].set_visible(False)
save("fig10_B3B6_profiling")

# Hinh 11 - B5: nhieu Edge node
B = pd.read_csv("results/B5_multinode.csv"); fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
for p, l, c in [("DQN-CAECO network-aware", "DQN-CAECO (network-aware)", C["net"]), ("Tuned rule", "Best tuned rule", C["rule"]), ("Always Cloud", "Always call Cloud", C["base"])]:
    q = B[B.policy == p]; ax[0].plot(q.N, q.cloud_busy_pct, "-o", color=c, label=l); ax[1].plot(q.N, q.p95_p2_wait_s, "-o", color=c, label=l)
for a in ax: a.set_xticks([1, 3, 5, 10, 20]); a.set_xlabel("Number of Edge nodes"); clean(a)
ax[0].set_ylabel("Cloud busy time (% of each 10-min cycle)"); ax[0].set_title("(a) Shared Cloud load", fontsize=12); ax[0].legend()
ax[1].set_ylabel("P2 response time, p95 (s)"); ax[1].set_title("(b) Waiting time for LLM answer", fontsize=12)
save("fig11_B5_multinode")
print("ok")

# Hinh 12 - A4: do that tren Raspberry Pi 5, mang thay doi theo lich (doan 15/07)
O = pd.read_csv("results/pi_outage_steps.csv"); lv = {"good": 0, "moderate": 1, "poor": 2, "unstable": 3, "unavailable": 4}
lc = ["#55A868", "#9CCB86", "#E0A526", "#E07B26", "#C0444A"]
fig, ax = plt.subplots(2, 1, figsize=(13, 5.6), sharex=True, gridspec_kw={"height_ratios": [1, 3.2]})
q = O[O.policy == "DQN-CAECO"]
for k, n_ in zip(q.step, q.net_true): ax[0].axvspan(k - 0.5, k + 0.5, color=lc[lv[n_]], lw=0)
ax[0].set_yticks([]); ax[0].set_title("Scheduled network to Cloud (tc netem) and real Cloud calls on Raspberry Pi 5", fontsize=12)
from matplotlib.patches import Patch
ax[0].legend(handles=[Patch(color=c, label=l) for l, c in zip(["Good", "Moderate", "Poor", "Unstable", "Unavailable"], lc)], ncol=5, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.05), frameon=False)
for p, l, c in [("DQN-CAECO", "DQN-CAECO (network-aware)", C["net"]), ("Rule C10 K3 H1", "Best tuned rule", C["rule"])]:
    q = O[O.policy == p]; ax[1].plot(q.step, q.latency_s.cumsum(), color=c, lw=2, label=l)
    f = q[(q.ok == 0)]; ax[1].scatter(f.step, q.latency_s.cumsum()[f.index], color=c, marker="x", s=40, zorder=3)
ax[1].set_xlim(-0.5, 143.5); ax[1].set_ylabel("Cumulative time waiting for Cloud (s)"); ax[1].set_xlabel("Cycle (10-min step) on test day Jul 15")
ax[1].text(0.01, 0.95, "× = failed call", transform=ax[1].transAxes, va="top", fontsize=9.5); ax[1].legend(loc="upper left", bbox_to_anchor=(0, 0.88)); clean(ax[1])
save("fig12_A4_real_outage_pi")
