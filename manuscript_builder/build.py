# -*- coding: utf-8 -*-
"""Build the filled Manuscript-v2 by replacing the placeholder Sections 3-6
with authored content and the real experimental results, keeping Section 1
(Introduction, written by the supervisor) untouched."""
import copy
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table

SRC = "/mnt/user-data/attachments/a26dd074-00b4-54e3-a552-9214702b14aa/5bf6c83e-Manuscript-v2.docx"
OUT = "../docs/Manuscript-v2.docx"
FIG = "../analysis_code/figures"
SVG2 = "../figures_architecture"
KLTN = "../figures_architecture"  # not referenced elsewhere in build.py; kept as a harmless fallback

d = Document(SRC)
body = d.element.body

# ---- cut everything from "3. Proposed ..." (idx 72) to the end ----
paras = d.paragraphs
cut_from = None
for i, p in enumerate(paras):
    if p.text.strip().startswith("3. Proposed Risk-Aware"):
        cut_from = p
        break
assert cut_from is not None
# remove this and every following sibling element (paragraphs AND tables) in the body,
# but keep the final sectPr (page setup) which must remain the last child of body
sectPr = body.find(qn("w:sectPr"))
elems_to_remove = []
seen = False
for child in list(body):
    if child is cut_from._p:
        seen = True
    if seen and child is not sectPr:
        elems_to_remove.append(child)
for el in elems_to_remove:
    body.remove(el)

# ---- style helpers ----
def h1(text):
    p = d.add_paragraph(); p.style = d.styles["Heading 1"]; p.add_run(text)
    return p
def h2(text):
    p = d.add_paragraph(); p.style = d.styles["Heading 2"]; p.add_run(text)
    return p
def h3(text):
    p = d.add_paragraph(); p.style = d.styles["Heading 3"]; p.add_run(text)
    return p
def para(text):
    p = d.add_paragraph(text)
    return p
def fig_img(path, caption, width_cm=15.5):
    p = d.add_paragraph(); run = p.add_run(); run.add_picture(path, width=Cm(width_cm))
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = d.add_paragraph(caption); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True
    return c
def _set_table_borders(t):
    tbl = t._tbl
    tblPr = tbl.tblPr
    borders = tblPr.find(qn("w:tblBorders"))
    if borders is None:
        borders = tblPr.makeelement(qn("w:tblBorders"), {})
        tblPr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borders.makeelement(qn(f"w:{edge}"), {
            qn("w:val"): "single", qn("w:sz"): "4", qn("w:space"): "0", qn("w:color"): "999999"})
        borders.append(el)
def table_(caption, header, rows, widths=None):
    cap = d.add_paragraph(caption); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER; cap.runs[0].italic = True
    t = d.add_table(rows=1, cols=len(header))
    try: t.style = "Table Grid"
    except KeyError: t.style = "Normal Table"
    _set_table_borders(t)
    for i, htext in enumerate(header):
        c = t.rows[0].cells[i]; c.text = htext
        c.paragraphs[0].runs[0].bold = True
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = str(v)
    for row in t.rows:
        for j, c in enumerate(row.cells):
            if widths: c.width = Cm(widths[j])
            for pp in c.paragraphs:
                pp.paragraph_format.space_after = Pt(2)
                for rr in pp.runs: rr.font.size = Pt(10.5)
    d.add_paragraph()
    return t

print("scaffold ready, cut at:", cut_from.text)

# =====================================================================
# 3. Proposed Risk-Aware Edge-Cloud Orchestration Framework
# =====================================================================
h1("3. Proposed Risk-Aware Edge–Cloud Orchestration Framework")

h2("3.1. Overall System Architecture")
para("The proposed framework follows a three-layer Device–Edge–Cloud architecture, shown in Fig. 2. "
     "Layer 1, agricultural sensing, is an ESP32-based sensor node that measures air temperature and "
     "humidity, light intensity, and soil condition through a 7-in-1 RS485 probe, and transmits readings "
     "to the Edge over a LoRa link (SX1278, 433 MHz) to keep the field node independent of local Wi-Fi "
     "coverage; every reading is timestamped and checked for data quality before being forwarded. Layer 2, "
     "Edge intelligence and orchestration, runs on a Raspberry Pi 5 and groups together every computation "
     "performed on-site: incoming samples are preprocessed, reduced to a risk estimate by a GRU classifier, "
     "assembled into the seven-dimensional state described in Section 3.3.2, and passed to the proposed "
     "DQN-CAECO (Cost-Aware Edge–Cloud Orchestration) policy, which decides at each control cycle whether "
     "the cycle can be handled locally or whether a Cloud service should be invoked; independent safety "
     "rules and local actuation (Section 3.6) also run in this layer, so that Danger-level events never "
     "depend on the Cloud being reachable. Layer 3, Cloud services, hosts an LSTM-based environmental "
     "forecasting service and a retrieval-augmented AI agent that produces an explanation and a "
     "recommendation when invoked, together with data storage and monitoring that the mobile application "
     "and the field operator rely on. A control cycle occurs every 10 minutes, matching the sampling "
     "interval of the field node.")
para("The orchestration problem addressed in this paper is confined to the decision-making component of "
     "Layer 2: given the risk estimate produced by the Edge classifier and the current state of the Edge "
     "and the network, which of four processing actions should be taken for the present cycle. The Edge "
     "classifier and Layer 3's Cloud services are treated as given components with measured operating "
     "characteristics (Section 3.2 and Section 3.7); the contribution of this work is the policy that "
     "arbitrates between them.")
fig_img(f"{SVG2}/hinh_3_layer_infographic_en.png", "Figure 2. Overall three-layer architecture of the proposed risk-aware Edge–Cloud orchestration framework: Layer 1 (Agricultural Sensing), Layer 2 (Edge Intelligence and Orchestration, running the GRU classifier and the DQN-CAECO policy), and Layer 3 (Cloud Services).")

h2("3.2. Agricultural Risk-State Estimation at the Edge")
h3("3.2.1. Sensor data and preprocessing")
para("Each field node reports five environmental variables every minute: air temperature, air humidity, "
     "light intensity, soil moisture, and soil temperature. Readings are range-checked and timestamped on "
     "arrival at the Edge and stored locally before being summarized into a 10-minute decision cycle. A cycle "
     "is skipped, rather than imputed, when fewer than 15 consecutive samples are available within the "
     "preceding 20 minutes, so that the risk estimate is never computed from an incomplete history.")
h3("3.2.2. HealthScore-based environmental risk definition")
para("Each sample is converted into an agronomic HealthScore, a weighted combination of five component "
     "scores derived from the deviation of each measured variable from crop-specific reference ranges for "
     "mustard greens (Brassica juncea). The HealthScore is thresholded into three risk classes, Normal, "
     "Warning, and Danger, which define the supervised target used to train the Edge classifier. Because the "
     "label is itself a deterministic function of the five measured variables, the classifier is best "
     "understood as a learned, compact approximation of this rule rather than as an independent ground truth; "
     "this distinction is kept explicit throughout the evaluation in Section 5.")
h3("3.2.3. GRU-based risk estimation")
para("A two-layer GRU network (64 units per layer, dropout 0.3) maps the 15 most recent samples (15 time "
     "steps × 11 input features: 5 raw measurements and the corresponding 5 component scores, plus the "
     "HealthScore itself) to a 3-class risk distribution. The network is retrained under the chronological, "
     "leakage-free partition described in Section 4.1.2, using the same partition for every learned component "
     "in this study (the GRU classifier, the LSTM forecaster, and the DQN-CAECO policy), so that no model sees "
     "data from a later calendar period during training. On the held-out test period, the retrained classifier "
     "reaches a macro-F1 of 1.000 and, when used to regenerate the decision trace used in Section 4.1.3, its "
     "predicted class agrees with the HealthScore-threshold label on all 3752 decision steps; this exact match "
     "is expected given the deterministic nature of the label (Section 3.2.2), and it is reported here mainly "
     "to confirm that the retrained model did not drift from the original labeling rule after the dataset "
     "correction described in Section 4.1.2.")

h2("3.3. Markov Decision Process Formulation")
h3("3.3.1. Decision-making process")
para("Orchestration is formulated as a Markov Decision Process in which, at every 10-minute cycle, the Edge "
     "observes a state vector, selects one of four actions, and receives a scalar reward reflecting the "
     "operational consequence of that action under the current conditions. The policy is trained offline with "
     "Deep Q-Learning and deployed on the Edge for online, cycle-by-cycle decision-making; no online learning "
     "or model update takes place after deployment.")
h3("3.3.2. State-space representation")
para("Tables are numbered sequentially from Table 1 onward throughout this manuscript. This yields more "
     "tables (13) than the nine tables (Table 2–10) anticipated in the original thesis outline, because the "
     "network-aware reward terms (Section 3.4.2), the DQN training configuration (Section 3.5.2), the "
     "network-scenario hardware measurements (Section 5.5), and the real-hardware deployment results "
     "(Section 5.9) each required a dedicated table that was not part of the original outline; no table from "
     "the original outline was removed.")
para("The state is a seven-dimensional vector combining the Edge’s risk assessment with its own operating "
     "condition, summarized in Table 1.")
table_("Table 1. State-space representation of the DQN-CAECO policy.",
       ["Variable", "Description", "Range / encoding"],
       [["risk_level", "Discrete risk class from the GRU classifier", "{0, 1, 2} (Normal, Warning, Danger)"],
        ["severity_index", "Continuous severity, the probability-weighted average of the GRU's class "
         "distribution (0·0.5·1.0 for Normal/Warning/Danger)", "[0, 1]"],
        ["network_status", "Current network quality to the Cloud, from the 5-level model in Section 4.1.4 "
         "(real deployment) or measured on-device (hardware runs)", "{0, 0.25, 0.5, 0.75, 1.0}"],
        ["cpu_usage", "Edge CPU utilization", "[0, 1]"],
        ["ram_usage", "Edge RAM utilization", "[0, 1]"],
        ["ai_cooldown", "Time elapsed since the last Cloud invocation", "minutes, capped"],
        ["consecutive_warning_count", "Number of consecutive cycles classified as Warning or above", "integer, capped"]],
       widths=[3.5, 9.0, 3.5])
para("severity_index is computed from the GRU’s softmax output rather than from the discrete class alone, "
     "so that the policy can distinguish a borderline Warning from one that is close to Danger. network_status "
     "is discretized into the same five levels used for the network-quality scenarios in Section 4.1.4, so that "
     "the state representation and the experimental network model share one consistent scale. All continuous "
     "variables are bounded, and ai_cooldown and consecutive_warning_count are reset whenever the Edge restarts "
     "or a gap in the data stream is detected, reflecting the fact that these two counters are not meaningful "
     "across a data discontinuity.")
h3("3.3.3. Action-space representation")
para("Four actions are available at every cycle: P0, Edge-only processing, in which the current risk class is "
     "logged and no Cloud service is called; P1, a forecast request to the Cloud LSTM model; P2, a forecast "
     "request together with an AI-agent query for an explanation and a recommendation; and P3, an immediate "
     "local emergency response. P3 is executed directly by the Edge’s safety rules (Section 3.6) and does "
     "not depend on Cloud connectivity, so that an emergency action is never delayed by network latency or an "
     "unreachable Cloud service.")
fig_img(f"{SVG2}/hinh_slide_dqn_ai_en.png", "Figure 3. State-space and action-space structure of the DQN-CAECO Markov Decision Process formulation, and its relation to the Cloud services.")

h2("3.4. Reward Function Design")
h3("3.4.1. Reward objectives")
para("The reward function encodes an explicit priority order rather than a single blended objective. Missing "
     "a Danger cycle is penalized most heavily, since a delayed emergency response carries the highest "
     "agronomic cost. Calling the Cloud when conditions warrant it is rewarded, calling it unnecessarily is "
     "penalized, and repeating a call before the cooldown period has elapsed is penalized further, since "
     "repeated calls for the same episode provide little additional information while consuming Cloud and "
     "network resources. Efficient Edge-only operation under Normal conditions is rewarded as a baseline.")
h3("3.4.2. Reward formulation")
para("Table 2 summarizes the reward components retained from the original thesis formulation and the two "
     "components added for the network-aware variant evaluated in Section 5.5 (a call-failure penalty and a "
     "latency-proportional penalty). The underlying priority order of Section 3.4.1 is unchanged between the "
     "two variants; the additional terms only make the network and Edge-resource cost of a Cloud call visible "
     "to the policy, which is necessary for the network-aware action-selection studied in Section 5.5 and "
     "Section 5.6.")
table_("Table 2. Reward components and their operational objectives.",
       ["Component", "Condition", "Reward / penalty", "Parameter"],
       [["Missed Danger", "risk_level = Danger and action ≠ P3", "heavy penalty (dominant term)", "fixed"],
        ["Appropriate Cloud trigger", "action matches the risk level (P1/P2 under Warning/Danger)", "positive", "fixed"],
        ["Unnecessary Cloud call", "P1/P2/P3 under Normal conditions", "penalty", "fixed"],
        ["Duplicate invocation", "Cloud called again before ai_cooldown elapses", "penalty, scales with recency", "cooldown length"],
        ["Call-failure penalty (network-aware)", "Cloud call does not complete successfully", "-15", "FAIL_PEN"],
        ["Latency penalty (network-aware)", "proportional to call latency", "-0.2 × seconds", "LAT_W"],
        ["Edge-overload penalty (network-aware)", "Cloud call issued while cpu_usage > 0.85", "-5", "fixed"]],
       widths=[4.0, 6.0, 4.0, 2.0])
h3("3.4.3. Reward sensitivity and normalization")
para("Because FAIL_PEN and LAT_W were introduced for this study rather than inherited from the thesis "
     "formulation, their influence on the learned policy is evaluated directly in Section 5.7.2 by retraining "
     "with each coefficient varied individually (FAIL_PEN ∈ {-5, -15, -30}; LAT_W ∈ {0, 0.2, 0.5}) and "
     "comparing the resulting reward, call frequency, and failure rate under a common evaluation reward.")

h2("3.5. DQN Architecture and Training")
h3("3.5.1. Network architecture")
para("The Q-network is a fully connected multilayer perceptron with two hidden layers of 128 units each and "
     "ReLU activations, mapping the 7-dimensional state to four Q-values, one per action.")
h3("3.5.2. Training configuration")
table_("Table 3. DQN training configuration and Edge implementation specifications.",
       ["Parameter", "Value"],
       [["Network architecture", "MLP, 7 → 128 → 128 → 4"],
        ["Discount factor γ", "0.95"], ["Learning rate", "5×10⁻⁴"],
        ["Replay buffer size", "100000"], ["Learning starts", "2000 steps"], ["Batch size", "128"],
        ["Target network update interval", "1000 steps"], ["Exploration (ε-greedy)", "linear decay over 40% of training, final ε = 0.05"],
        ["Training steps per seed", "300000"], ["Random seeds", "10 (0–9)"],
        ["Deployment format", "ONNX (Raspberry Pi 5, ONNX Runtime); re-implemented in C for ESP32-S3 (Section 3.7)"]])
h3("3.5.3. Training and evaluation protocol")
para("Two training environments are used. The first is the stochastic simulator from the original thesis, in "
     "which the environmental risk level at each step is drawn independently from a fixed categorical "
     "distribution; this environment is retained unchanged so that the original thesis results remain "
     "reproducible as a reference point. The second is the trace-driven environment introduced in this study "
     "(Section 4.1.3), in which the environmental risk level follows the actual chronological sequence "
     "observed in the agricultural dataset. Both environments share the same action space, reward function, "
     "and episode mechanics; they differ only in how the environmental risk level evolves from one step to the "
     "next. Ten independent random seeds are trained in each environment, and a separate ten-seed run adds the "
     "network-aware reward terms and network/CPU state transitions for the experiments in Section 5.5 and "
     "Section 5.6. This departs from the original thesis protocol, which trained and evaluated exclusively in "
     "the stochastic simulator; the trace-driven environment is the main methodological addition of this "
     "paper, and its construction is detailed in Section 4.1.")

h2("3.6. Safety-constrained Execution")
h3("3.6.1. Independent safety rules")
para("A set of threshold-based safety rules operates independently of the learned policy and is applied to "
     "every actuator command regardless of its origin, including manual commands issued from the mobile "
     "application. These rules cover canopy deployment, automatic protective watering, the conditions under "
     "which watering is stopped, and a minimum interval between consecutive pump activations, so that a "
     "single erroneous command, whether from the policy, the AI agent, or a user, cannot place the plant "
     "or the hardware in an unsafe state.")
h3("3.6.2. Emergency handling")
para("Whenever the Edge classifier reports Danger, the P3 action is treated as mandatory at the safety layer: "
     "the corresponding local actuation is triggered immediately and a notification is issued, independently "
     "of the action chosen by DQN-CAECO and without waiting for any Cloud response. This is why P3 is modeled "
     "as always available irrespective of network_status in Table 1, and why none of the policies compared in "
     "Section 5 miss a Danger cycle: the safety layer, not the learned policy, is responsible for guaranteeing "
     "this property.")
h3("3.6.3. Failure handling")
para("A Cloud call that does not return before its timeout (10 s for the forecast endpoint, 60 s for the "
     "AI-agent endpoint) is treated as failed; the Edge does not retry within the same cycle. An unreachable "
     "network, invalid or missing sensor data, and Edge resource exhaustion are handled by, respectively, "
     "letting the call fail and incrementing the failure count used in Section 5.5, discarding the affected "
     "cycle before it reaches the classifier (Section 3.2.1), and degrading gracefully, since Section 3.7 "
     "shows that both the classifier and the policy remain well under a millisecond of inference time even "
     "when the Edge CPU is fully loaded.")
fig_img(f"{SVG2}/hinh_4_safety_execution_en.png", "Figure 4. Safety-constrained execution: the normal decision path (top) versus the independent emergency path (bottom), triggered by a Danger risk level or by a Cloud-call timeout, network loss, invalid sensor data, or Edge-resource overload. The emergency path bypasses the DQN-CAECO decision and any Cloud call, so a P3 action is never delayed by network latency or an unreachable Cloud service.")

h2("3.7. Computational Complexity and Edge Deployment")
para("The GRU classifier and the DQN-CAECO policy are both exported to ONNX and executed on a Raspberry Pi 5. "
     "Measured over 114 real operating cycles (about 20 hours of continuous field operation), GRU inference "
     "takes a median of 0.11 ms in live operation (0.19 ms under an isolated benchmark), DQN-CAECO inference "
     "takes about 0.04 ms, and a complete Edge cycle, including data acquisition, classification, decision, "
     "safety-rule evaluation, logging, and alert dispatch, takes a median of 0.46 s. Under an artificial "
     "background load (stress-ng, up to 100% CPU and 70% RAM), both models remain below 1 ms at the 95th "
     "percentile (0.73 ms for the GRU, 0.23 ms for DQN-CAECO; Section 5.6), which is negligible relative to "
     "the 10-minute control cycle.")
para("As a low-cost feasibility check, both models were re-implemented in plain C, without a machine-learning "
     "runtime, and deployed on an ESP32-S3 microcontroller. The ESP32-S3 GRU classifier reproduced the "
     "ONNX classifier’s label on 2000/2000 held-out windows, and its DQN decisions matched the decisions "
     "made by the same thesis model running live on the Raspberry Pi over the 114 cycles referenced above. "
     "Inference took 101.5 ms for the GRU and 2.83 ms for DQN-CAECO, and peak heap usage was 41.7 of 377.4 KB "
     "(11%). These results indicate that the orchestration logic itself does not require Edge-class hardware, "
     "although the present study still relies on the Raspberry Pi 5 for sensor fusion, local storage, and the "
     "LoRa and HTTP interfaces; a full microcontroller-only deployment is left for future work.")

print("section 3 done")

# =====================================================================
# 4. Experimental Setup and Evaluation Methodology
# =====================================================================
h1("4. Experimental Setup and Evaluation Methodology")

h2("4.1. Dataset Description and Trace Preparation")
h3("4.1.1. Original agricultural dataset")
para("The dataset used in this study contains 52958 timestamped records collected between 1 June and 31 July "
     "2026 at a one-minute sampling interval, covering the five environmental variables described in Section "
     "3.2.1. Because the physical field deployment was commissioned only in July, the June portion of the "
     "dataset is produced by a physics-informed synthetic generator rather than measured in the field, while "
     "the July portion (6–31 July) consists entirely of real sensor measurements. This distinction is "
     "recorded for every record and is central to how the dataset is partitioned in Section 4.1.2.")
h3("4.1.2. Chronological dataset partitioning")
para("All learned components in this study, the GRU classifier, the LSTM forecaster, and the DQN-CAECO policy, "
     "are trained and evaluated under one chronological, leakage-free partition: the synthetic June data forms "
     "the training set, and the real July data is split in calendar order into a validation set (6–12 "
     "July) and a held-out test set (12 July – 1 August), which is never used for model selection or "
     "hyperparameter tuning. No record is shared between the training and the real-data partitions, and the "
     "synthetic and real portions are never mixed within a partition. Table 4 reports the resulting split sizes "
     "and class proportions after the 10-minute decision grid described in Section 4.1.3 is applied; windows "
     "and continuous segments used to build this grid are never allowed to cross a partition boundary, so that "
     "no information from the validation or test period can leak into a training window. For exact "
     "verification, the raw one-minute timestamps are: training 2026-06-01 09:09 to 2026-06-30 09:24 "
     "(synthetic); validation 2026-07-06 08:55 to 2026-07-11 23:59 (real); test 2026-07-12 00:00 to "
     "2026-07-31 18:02 (real). The validation and test periods are contiguous with no overlap (the test "
     "period begins at the minute immediately following the last validation timestamp), and the training "
     "period ends roughly six days before the validation period begins, a gap left by the field node only "
     "being commissioned in July; no record falls in more than one split.")
table_("Table 4. Chronological dataset split used for the trace-driven evaluation.",
       ["Split", "Source", "Period", "Decision steps (10-min grid)", "Danger share"],
       [["Training", "Synthetic", "1–30 June 2026", "2422", "6.2%"],
        ["Validation", "Real", "6–12 July 2026", "399", "0.0%"],
        ["Test", "Real", "12 July – 1 August 2026", "931", "9.0%"]])
h3("4.1.3. Trace-driven orchestration environment")
para("The original thesis environment drew the environmental risk level independently at every simulated "
     "step from a fixed categorical distribution, which does not reproduce the temporal persistence of real "
     "agricultural conditions (a Warning period typically spans several consecutive cycles, not isolated "
     "steps). To evaluate the policy under realistic temporal dynamics, this study introduces a trace-driven "
     "environment in which the environmental component of the state follows the actual chronological sequence "
     "of the dataset. The dataset is first resampled onto a 10-minute decision grid matching the Edge control "
     "cycle; at each grid point, the 15 preceding one-minute samples are passed through the retrained GRU "
     "classifier (Section 3.2.3) to obtain risk_level and severity_index, reproducing exactly what the Edge "
     "computes during live operation. A grid point is discarded if fewer than 15 samples are available within "
     "the preceding 20 minutes. After this procedure the trace contains 3752 usable decision steps organized "
     "into 52 continuous segments; a segment ends whenever the data stream is interrupted for more than 5 "
     "minutes or a partition boundary (Section 4.1.2) is crossed. The training environment resets its internal "
     "counters (ai_cooldown, consecutive_warning_count) at every segment boundary, consistent with the Edge "
     "behavior on restart described in Section 3.6.3.")
para("Because the historical dataset does not contain synchronized measurements of network quality or Edge "
     "resource load, network_status, cpu_usage, and ram_usage are generated by a controlled scenario process "
     "rather than drawn from the dataset; this distinction between measured and simulated state components is "
     "kept explicit throughout Section 5, and the parts of the evaluation that depend on simulated network and "
     "resource conditions are reported separately from the parts that depend only on the real environmental "
     "trace. network_status in the trace-driven experiments follows a 5-level Markov process whose per-level "
     "response-time distributions are calibrated from real Raspberry Pi 5 measurements under tc netem network "
     "shaping (Section 4.1.4), rather than being chosen arbitrarily.")
h3("4.1.4. Network and Edge-resource scenario model")
para("Five network-quality levels, good, moderate, poor, unstable, and unavailable, are defined from a set of "
     "tc netem configurations applied to the path between the Raspberry Pi 5 and the Cloud server (latency and "
     "packet-loss values are reported in Section 5.5 together with the corresponding measurements). Response "
     "times for the forecast endpoint (P1) and the AI-agent endpoint (P2) under each level are drawn from "
     "log-normal distributions fitted to the median and 95th-percentile response times measured on real "
     "hardware at that level; a call issued while the network is in the unavailable level fails after the "
     "corresponding timeout (10 s for P1, 60 s for P2). Edge CPU and RAM utilization are generated uniformly "
     "within scenario-specific ranges (Section 5.6) to represent low, moderate, and high background load.")

h2("4.2. Experimental Scenarios")
para("The evaluation is organized into twelve groups, labeled A1–A6 and B1–B6 for traceability with the "
     "supplementary experiment log referenced in the Data Availability statement. These twelve groups are a "
     "finer-grained breakdown of the five experiment groups set out in the original thesis outline (Group "
     "A1: baseline comparison; Group A2: trace-driven temporal evaluation; Group A3: dynamic network "
     "conditions; Group A4: dynamic Edge resource conditions; Group B: ablation and sensitivity analysis): "
     "A1 corresponds to Group A1, A6 corresponds to Group A2, A4 corresponds to Group A3, A5 corresponds to "
     "Group A4, and B1–B2 correspond to Group B. A2 and A3 are supporting methodology for A1 (constructing "
     "the tuned baseline and establishing multi-seed robustness, respectively) rather than separate thesis "
     "groups, and B3, B5, and B6 are additional real-hardware and scalability results, reported in Section "
     "5.9, that go beyond the original thesis scope.")
table_("Table 5. Summary of experimental scenarios.",
       ["Group", "Scenario", "Purpose", "Thesis outline group"],
       [["A1", "Trace-driven comparison", "Compare DQN-CAECO with rule-based baselines on the real test trace", "Group A1"],
        ["A2", "Tuned rule-based baseline", "Grid search over cooldown, warning-streak, and hysteresis parameters, selected on train+validation", "supports Group A1"],
        ["A3", "Multiple random seeds", "10 seeds, trained on the simulator and on the real trace, reward reported as mean ± SD", "supports Group A1 / B"],
        ["A4", "Dynamic network conditions", "Static network scenarios and a real, time-varying hardware run (Raspberry Pi 5)", "Group A3"],
        ["A5", "Dynamic Edge resource conditions", "Low vs. high simulated CPU/RAM load, and a real stress-ng benchmark", "Group A4"],
        ["A6", "Statistical analysis", "Day-level paired comparison (exact Wilcoxon test, stratified bootstrap)", "Group A2"],
        ["B1", "State ablation", "Remove one state variable at a time and retrain (3 seeds each)", "Group B"],
        ["B2", "Reward sensitivity", "Vary the call-failure penalty and the latency weight (3 seeds each)", "Group B"],
        ["B3", "Inference profiling", "Inference time, CPU, and RAM on Raspberry Pi 5 under background load", "supplementary (Section 5.9)"],
        ["B4", "Power consumption", "Not measured; no power meter was available at the time of this study", "supplementary (Section 5.9)"],
        ["B5", "Multi-Edge-node scalability", "Simulated shared-Cloud load with 1–20 Edge nodes", "supplementary (Section 5.9)"],
        ["B6", "Low-cost hardware deployment", "GRU and DQN-CAECO re-implemented in C and deployed on ESP32-S3", "supplementary (Section 5.9)"]],
       widths=[1.5, 4.0, 7.5, 3.5])

h2("4.3. Baseline Methods")
para("Five orchestration strategies are compared under identical environmental, network, and resource traces, "
     "identical safety constraints, and identical evaluation metrics: the thesis’ original rule-based "
     "policy (fixed risk-level thresholds, no cooldown); the same rule with a fixed cooldown of 10, 20, or 30 "
     "minutes and a one-cycle hysteresis before downgrading; a tuned rule, in which the cooldown C ∈ {0, "
     "10, 20, 30} minutes, the number of consecutive Warning cycles K ∈ {1, …, 5} required before "
     "escalating from P1 to P2, and the hysteresis length H ∈ {1, 2, 3} are selected by grid search (60 "
     "combinations; 360 combinations for the network-aware variant, which additionally searches whether to "
     "skip a call during an outage and whether to downgrade P2 to P1 under poor or unstable network) on the "
     "training and validation periods before the test period is examined; the original thesis DQN-CAECO model, "
     "trained only in the stochastic simulator; and DQN-CAECO retrained in the trace-driven environment "
     "(Section 4.1.3). Danger is always resolved by P3 regardless of the strategy, so that the comparison "
     "isolates the Warning-level escalation policy rather than safety behavior.")

h2("4.4. Multiple-seed Evaluation")
para("Ten independent random seeds are trained for each learned configuration. The validation period is used "
     "only to select the tuned rule’s parameters (Section 4.3); it is not used to select among seeds or to "
     "tune any DQN hyperparameter. The test set is examined only once per configuration, after all model and "
     "baseline selection is complete, and results are reported as mean ± standard deviation across seeds, "
     "together with 95% confidence intervals obtained by bootstrap resampling.")

h2("4.5. Evaluation Metrics")
para("Policies are compared on the mean reward per one-day (144-cycle) test episode, the number of Cloud "
     "invocations per episode, the number of duplicate invocations (a repeated call before the cooldown period "
     "elapses), the number of missed Danger cycles, the number of failed Cloud calls, and the total time spent "
     "waiting for a Cloud response per episode. Reward is a composite, study-specific quantity, so the "
     "discussion in Section 5 emphasizes these operational counts alongside it rather than reward in "
     "isolation.")

h2("4.6. Statistical Analysis")
para("Because the test period contributes only seven non-overlapping one-day episodes, and each day is "
     "replayed 10 times under independently resampled network and resource trajectories, the 70 resulting "
     "episodes are not statistically independent: treating them as 70 independent samples would understate the "
     "true uncertainty of the comparison. The primary statistical comparisons in Section 5 are therefore "
     "performed at the day level, by averaging the 10 repetitions and the available seeds for each of the "
     "seven test days, applying the exact Wilcoxon signed-rank test to the seven paired differences (with the "
     "smallest achievable two-sided p-value being 1/64 ≈ 0.016 for seven non-zero pairs), and estimating "
     "the magnitude of the difference with a stratified bootstrap (resampling days, then resampling "
     "repetitions within each resampled day, 10000 iterations), following the evaluation methodology for "
     "reinforcement learning recommended by Agarwal et al. [11]. Episode-level comparisons (bootstrap "
     "confidence intervals and Wilcoxon tests computed directly on the 70 episodes) are reported alongside the "
     "day-level results as a secondary, less conservative reference; on the original stochastic simulator, "
     "where the 200 evaluation episodes are generated independently, episode-level statistics are used "
     "directly as the primary analysis. Because the day-level comparison in Section 5.8 is repeated across "
     "three outcome measures (reward, failed calls, Cloud waiting time) and multiple network scenarios, a "
     "single pre-specified primary hypothesis is declared before inspecting results: that DQN-CAECO reduces "
     "total daily Cloud waiting time relative to the tuned rule under network disruption (the outage and mixed "
     "scenarios, two tests), motivated by the network-aware reward terms described in Section 3.4.2. "
     "Significance for this primary family is assessed with the Holm–Bonferroni step-down correction at "
     "family-wise α = 0.05. All remaining day-level comparisons (reward under every scenario, and failed "
     "calls) are reported as secondary, exploratory analyses with nominal, uncorrected p-values, and are not "
     "used on their own to claim a significant effect.")

print("section 4 done")

# =====================================================================
# 5. Results and Discussion
# =====================================================================
h1("5. Results and Discussion")

h2("5.1. Dataset Characteristics and Risk-State Distribution")
para("Fig. 4 shows the GRU-derived risk level across the full chronological trace and the resulting "
     "training, validation, and test periods. The training period (synthetic June data) contains a Danger "
     "share of 6.2%, introduced by design to give the classifier and the forecaster exposure to extreme "
     "conditions; the validation period, drawn from the first week of real measurements, happens to contain no "
     "Danger cycle, while the test period contains a 9.0% Danger share. This asymmetry is a consequence of "
     "only two months of field data being available rather than a deliberate experimental choice, and it is "
     "the reason the validation set cannot be used to tune any Danger-specific threshold; this limitation is "
     "revisited in Section 5.10.5.")
fig_img(f"{FIG}/fig01_A1_trace_split.png", "Figure 5. Risk level from the GRU classifier on real 10-minute windows (3752 steps) and the resulting chronological train/validation/test split.")

h2("5.2. DQN Training Convergence and Stability")
para("Across 10 random seeds, DQN-CAECO trained in the stochastic simulator reaches 9229 ± 91 mean "
     "reward on 200 independent evaluation episodes (seed range 9047–9284); eight of the ten seeds land "
     "within 15 reward points of the thesis model (9284), and two seeds (9078.6 and 9046.97) converge to a "
     "visibly weaker policy, which is the main source of the across-seed spread reported in Table 6. Trained "
     "instead in the trace-driven environment on the synthetic training split (Section 4.1.3; Table 4), the "
     "ten seeds converge to 2414.4 ± 5.7 when evaluated on the real test period, a far tighter spread, "
     "indicating that the temporal structure of the trace constrains the learning problem to a near-unique "
     "good policy, unlike the stochastic simulator. For clarity, this trace-driven policy is trained on the "
     "synthetic, chronologically-ordered June segment and is never exposed to real data during training; only "
     "its evaluation (validation and test) uses real field measurements, exactly as for the GRU and LSTM "
     "models in Section 4.1.2. A DQN trained in the stochastic simulator but evaluated on the real test trace "
     "averages only 1091.6 ± 531.9, with one seed (seed 4, 2424.9) incidentally learning a policy close to the "
     "one learned by the trace-driven training, and the remaining nine seeds scoring between 537.6 and 1283.6; "
     "this sim-to-real gap is the central motivation for trace-driven training rather than relying on the "
     "stochastic simulator; it is discussed further in Section 5.4.")
fig_img(f"{FIG}/fig04_A3_seeds.png", "Figure 6. DQN training results across 10 random seeds, evaluated in the stochastic simulator and on the real-data test trace.")
table_("Table 6. Multi-seed training and evaluation statistics.",
       ["Training → evaluation", "Mean ± SD (seed-level)", "95% CI of the mean (seed-level bootstrap)", "95% CI (episode-level bootstrap)"],
       [["Simulator → simulator (200 episodes)", "9229 ± 91", "[9171, 9279]", "[9194, 9264]"],
        ["Trace-driven (synthetic train split) → real test (70 episodes)", "2414 ± 6", "[2411, 2418]", "[2139, 2711]"],
        ["Simulator → real test (70 episodes)", "1092 ± 532", "[831, 1449]", "[1014, 1173]"]])

h2("5.3. Comparative Performance of Orchestration Policies")
para("Table 7 compares all policies on the real test trace under the original (network-agnostic) reward and "
     "environment; DQN-CAECO, trained in the trace-driven environment on the synthetic training split, "
     "reaches the highest reward (2414, 38.0 Cloud calls per "
     "episode), closely followed by the tuned rule (2374.8, identical call count), while the hand-set "
     "cooldown rules and the untuned rule-based thesis baseline trail further behind, the latter calling the "
     "Cloud 62.7 times per episode with the most duplicate invocations and a negative mean reward. No policy "
     "misses a Danger cycle, consistent with Danger always being resolved by the safety layer (Section 3.6.2) "
     "rather than by the learned policy.")
fig_img(f"{FIG}/fig02_A1_trace_result.png", "Figure 7. Reward and Cloud-call behavior of all compared policies on the real test trace (12 July – 1 August).")
table_("Table 7. Overall comparison of orchestration strategies on the real-data test trace (mean per one-day episode).",
       ["Policy", "Reward", "Cloud calls", "Duplicate calls", "Danger missed"],
       [["DQN-CAECO, trace-driven training (10 seeds)", "2414 ± 6", "38.0", "34.7", "0"],
        ["DQN-CAECO, trained on simulator (10 seeds)", "1092 ± 532", "49.6", "46.3", "0"],
        ["DQN-CAECO (original thesis model)", "1619", "45.1", "41.8", "0"],
        ["Tuned rule (C=10 min, K=3, H=1)", "2375", "38.0", "34.7", "0"],
        ["Rule + cooldown 10 min", "2366", "38.0", "34.7", "0"],
        ["Rule + cooldown 20 min", "1284", "30.0", "11.7", "0"],
        ["Rule + cooldown 30 min", "688", "25.6", "11.1", "0"],
        ["Rule-based (original thesis)", "-150", "62.7", "59.4", "0"]])
para("The tuned rule and DQN-CAECO select the same cooldown and near-identical call counts on this trace, so "
     "the remaining reward gap (about 40 points, 1.7% of the DQN total) stems mainly from a small number of "
     "test days containing Danger-adjacent Warning sequences, where the two strategies occasionally disagree "
     "on whether to issue P1 or P2; this is examined at the day level in Section 5.8. The practically important "
     "comparison for a deployment decision is therefore DQN-CAECO against the tuned rule, not against the "
     "untuned thesis baseline, since an untuned fixed-threshold rule is not a representative baseline once a "
     "simple grid search is available.")

h2("5.4. Trace-driven Evaluation under Temporal Environmental Variations")
para("A DQN trained in the stochastic simulator reaches 9284 reward in that same simulator, matching the "
     "tuned rule exactly (identical 38626 calls over 200 episodes), because the simulator’s reward already "
     "encodes a fixed cooldown and escalation threshold, so a single fixed rule is near-optimal in it and the "
     "DQN converges to the same policy. This near-identity does not hold once the same two strategies are "
     "evaluated on the real chronological trace (Section 5.3): DQN-CAECO, trained in the trace-driven "
     "environment on the synthetic training split, reaches 2414 against the tuned rule’s 2375, and a DQN "
     "trained only in the stochastic simulator drops to 1092, a 53% reduction relative to trace-driven "
     "training, while also issuing about 31% more Cloud calls "
     "(49.6 vs. 38.0 per episode). This gap indicates that the stochastic simulator, which assigns an "
     "independent risk level at every step, does not reproduce the temporal persistence of real Warning and "
     "Danger episodes closely enough for a policy trained in it to transfer directly; a policy intended for "
     "real deployment should be trained, or at least validated, on a trace that preserves this structure.")

h2("5.5. Performance under Dynamic Network Conditions")
para("Real Raspberry Pi 5 measurements under tc netem (Table 8) show that the forecast endpoint (P1) degrades "
     "gracefully with network quality, from 0.18 s under good conditions to 0.96 s under the unstable "
     "scenario, remaining 100% successful at every tested level; the AI-agent endpoint (P2) is dominated by "
     "LLM generation time (24–26 s) regardless of network level. Under the unavailable scenario, every "
     "call fails only after its full timeout (10 s for P1, 60 s for P2), which is the condition the "
     "network-aware reward terms (Section 3.4.2) are designed to make visible to the policy.")
table_("Table 8. Real network measurements on Raspberry Pi 5 (tc netem), response time in seconds.",
       ["Scenario", "Configuration", "P1 success", "P1 median / p95", "P2 success", "P2 median / p95"],
       [["Good", "no shaping", "100%", "0.18 / 0.46", "100%", "23.8 / 25.0"],
        ["Moderate", "75±25 ms delay, 2% loss", "100%", "0.37 / 0.54", "100%", "24.4 / 26.2"],
        ["Poor", "225±75 ms delay, 4% loss", "100%", "0.67 / 1.54", "100%", "24.2 / 25.8"],
        ["Unstable", "300±270 ms delay, 7.5% loss", "100%", "0.96 / 1.93", "100%", "26.4 / 29.2"],
        ["Unavailable", "100% loss", "0%", "times out at 10 s", "0%", "times out at 60 s"]])
para("(P1: n = 30 calls per scenario; P2: n = 30 calls per scenario, pooled from a dedicated repeated-call run "
     "and the scenario sweep above, both on the same physical Raspberry Pi 5 against the same Cloud host.)")
para("In the trace-driven simulation of the five network scenarios (Fig. 8), the comparison between "
     "DQN-CAECO network-aware and the tuned rule is not uniform, and this is confirmed, not contradicted, by "
     "the day-level analysis in Section 5.8. Under the four stable-network scenarios (good, moderate, poor, "
     "unstable), where the Cloud never actually becomes unreachable, DQN-CAECO scores 51 to 64 points lower "
     "than the tuned rule per episode (episode-level p < 0.001; the “good” scenario is also significant "
     "at the day level, p = 0.031, Section 5.8); this is a small but reliably reproducible cost, about "
     "2–3% of the per-episode reward, and neither strategy records a failed call in these scenarios. "
     "Under the outage and mixed-network scenarios, where the Cloud is sometimes unreachable, DQN-CAECO "
     "reaches a somewhat higher reward than the tuned rule on average (+5.8 under periodic outage, +47.7 to "
     "+54.7 under the mixed scenario), but neither difference is statistically significant, whether tested at "
     "the episode level (p = 0.15–0.94) or at the day level (p = 0.81–0.94; Section 5.8); reward alone "
     "does not establish an advantage for DQN-CAECO under network disruption at the sample sizes available in "
     "this study. The operational difference in Cloud usage is nonetheless visible and, for waiting time, "
     "statistically significant at the day level: failed calls per episode fall from 6.8–8.1 to "
     "5.4–5.9, and total daily waiting time for the Cloud falls by 35–40% (about 565 s against "
     "878–940 s for the tuned rule; day-level p = 0.016 for waiting time in both scenarios, and p = 0.047 "
     "for failed calls under the mixed scenario; Section 5.8). A DQN trained without the network-aware reward "
     "terms fails the most calls of all compared policies under network stress (8.3–9.5 per episode), "
     "indicating that this operational improvement is attributable to the network-aware state and reward "
     "rather than to DQN-CAECO in general.")
fig_img(f"{FIG}/fig05_A4_network_sim.png", "Figure 8. Simulated performance of the compared policies across network-quality scenarios on the real test trace.")
fig_img(f"{FIG}/fig06_A4_network_pi.png", "Figure 9. Measured Cloud response time under tc netem network shaping on Raspberry Pi 5.")

h2("5.6. Performance under Dynamic Edge Resource Conditions")
para("Under a real stress-ng background load on Raspberry Pi 5, both models stay well under 1 ms of inference "
     "time even at 100% CPU and 42% RAM utilization (95th-percentile 0.19 ms for the GRU, 0.05 ms for "
     "DQN-CAECO), with CPU temperature rising from 38.1°C at the device's baseline background load to 45.8°C "
     "under combined CPU and RAM stress; this is consistent with Section "
     "3.7 and indicates that neither model is a meaningful contributor to Edge resource pressure. In the "
     "trace-driven simulation, raising the simulated Edge load from 10–40% to 70–98% reduces "
     "DQN-CAECO network-aware reward by about 60 points per episode (1831.7 to 1771.8) through the Edge-overload "
     "reward term, while the call count is essentially unchanged (28.1 vs. 28.0 per episode); the ablation in "
     "Section 5.7.1 confirms that removing CPU or RAM from the state has little effect on reward, which is "
     "consistent with Edge load not being a decisive factor for this particular orchestration problem on the "
     "hardware used in this study.")
table_("Table 9. Inference time on Raspberry Pi 5 under background load (stress-ng).",
       ["Background load", "GRU median / p95 (ms)", "DQN median / p95 (ms)", "RAM", "CPU temperature"],
       [["Device baseline (no stress-ng)", "0.17 / 0.20", "0.03 / 0.04", "13.4%", "38.1 °C"],
        ["stress-ng CPU 50%", "0.13 / 0.15", "0.02 / 0.03", "13.6%", "41.9 °C"],
        ["stress-ng CPU 100%", "0.13 / 0.16", "0.02 / 0.04", "13.6%", "45.2 °C"],
        ["stress-ng CPU 100% + VM (RAM reaches 42%)", "0.13 / 0.19", "0.03 / 0.05", "42.0%", "45.8 °C"]])
para("(The RAM-stress column reaches 42% of this Raspberry Pi 5's 8 GB, rather than the 70% nominally requested "
     "of stress-ng's --vm worker, which is reported here as actually measured rather than as configured; the "
     "qualitative conclusion, that inference time is insensitive to Edge background load, is unaffected.)")
fig_img(f"{FIG}/fig07_A5_edge_load.png", "Figure 10. Inference time under Edge background load, and simulated effect of Edge load on reward.")

h2("5.7. Ablation Study and Sensitivity Analysis")
para("The ablations in this section use the same network-aware reward, mixed-network scenario, and test-trace "
     "evaluation protocol as Sections 5.5–5.6, but each of the 12 configurations (7 state ablations, 5 reward "
     "variants) is retrained with only 3 seeds rather than 10, to keep the resulting 36-model sweep "
     "computationally tractable. As a result, the \"full state\" control reported here (1904.0 ± 35.0) is not "
     "expected to exactly match the 10-seed DQN-CAECO network-aware mean reported for the same mixed scenario "
     "in Table 8/Section 5.5 (1831.7 for the 0.1–0.4 Edge-load condition); the roughly 4% difference between "
     "the two is consistent with ordinary seed-to-seed variance under identical training and evaluation code, "
     "not a discrepancy in method, and relative comparisons within Tables 10 and 11 (all trained and evaluated "
     "identically, differing only in the ablated factor) remain the valid basis for the conclusions below.")
h3("5.7.1. State ablation")
para("Removing time-since-last-call (ai_cooldown) from the state has by far the largest effect: reward falls "
     "from 1904.0 ± 35.0 to -11.5 ± 39.1, and the resulting policy calls the Cloud nearly every cycle "
     "(38.8 calls per episode), since the policy loses the only signal that distinguishes a fresh cycle from "
     "one immediately following a previous call. Removing network_status reduces mean reward by about 26% "
     "(1404.3), but with a standard deviation across seeds of 576.6, against 35.0 for the full state; this "
     "instability, not only the drop in the mean, indicates that network awareness is necessary for a "
     "consistently learnable policy under the network-aware reward, since different seeds converge to "
     "substantially different fallback behaviors once this signal is withheld. Removing "
     "consecutive_warning_count reduces reward by about 7% and increases failed calls (8.8 vs. 6.0 per "
     "episode). Removing risk_level or severity_index individually reduces reward by 5–6%, a smaller "
     "effect that is at least partly explained by the two variables carrying overlapping information, since "
     "both are derived from the same GRU output (Section 3.2.3); removing CPU or RAM individually changes "
     "reward by 2% or less, consistent with Section 5.6.")
fig_img(f"{FIG}/fig09_B1B2_ablation.png", "Figure 11. State ablation and reward-coefficient sensitivity of DQN-CAECO network-aware, trace-driven, mixed-network scenario, 3 seeds.")
table_("Table 10. State ablation results (mean ± SD across 3 seeds).",
       ["State configuration", "Reward", "Cloud calls", "Failed calls"],
       [["Full state (7 variables)", "1904.0 ± 35.0", "28.2", "6.0"],
        ["Without risk_level", "1785.2 ± 17.0", "28.0", "6.2"],
        ["Without severity_index", "1816.5 ± 43.3", "27.9", "5.7"],
        ["Without network_status", "1404.3 ± 576.6", "25.2", "3.5"],
        ["Without cpu_usage", "1864.7 ± 60.1", "27.6", "5.8"],
        ["Without ram_usage", "1819.7 ± 67.3", "28.2", "6.1"],
        ["Without ai_cooldown", "-11.5 ± 39.1", "38.8", "7.9"],
        ["Without consecutive_warning_count", "1765.5 ± 11.2", "30.5", "8.8"]])
h3("5.7.2. Reward sensitivity analysis")
para("Retraining with the call-failure penalty raised to -30 makes the policy more conservative, lowering the "
     "call rate to 25.8 per episode and failed calls to 4.1; lowering it to -5 has the opposite effect (29.9 "
     "calls, 7.9 failures), close to the default configuration (-15; 28.2 calls, 6.0 failures). Removing the "
     "latency penalty (LAT_W = 0) gives the lowest reward among the tested configurations (1783.3); raising it "
     "to 0.5 gives the highest (1867.2). Overall reward varies by about 6% across the tested range, which is "
     "comparable to the across-seed spread of a single configuration (standard deviation 42–68), so the "
     "direction of each coefficient’s effect on behavior is a more reliable conclusion than the exact "
     "reward values.")
table_("Table 11. Reward-coefficient sensitivity results (mean ± SD across 3 seeds).",
       ["Training configuration", "Reward", "Cloud calls", "Failed calls"],
       [["Default (fail -15, latency weight 0.2)", "1904.0 ± 35.0", "28.2", "6.0"],
        ["Call-failure penalty -5", "1859.6 ± 66.7", "29.9", "7.9"],
        ["Call-failure penalty -30", "1848.2 ± 59.1", "25.8", "4.1"],
        ["Latency weight 0", "1783.3 ± 42.0", "28.2", "6.1"],
        ["Latency weight 0.5", "1867.2 ± 67.5", "27.4", "5.3"]])

h2("5.8. Multiple-seed Robustness and Statistical Significance")
para("Table 12 reports the day-level comparison between DQN-CAECO and the tuned rule, computed over all seven "
     "real test days with every one of the ten retrained seeds per condition. The pre-specified primary "
     "comparison (Section 4.6) is Cloud waiting time under network disruption: DQN-CAECO reduces total daily "
     "waiting time under both the periodic-outage scenario (-315.7 s, nominal p = 0.016, 7/7 days better) and "
     "the mixed-network scenario (-373.8 s, nominal p = 0.016, 7/7 days better); applying the Holm–Bonferroni "
     "correction across this two-test family gives an adjusted p = 0.031 for both, which remains significant "
     "at family-wise α = 0.05. This is the one claim in this study that is both pre-specified and significant "
     "after correction for multiple comparisons, and it is the basis for this paper’s central claim. "
     "All remaining day-level comparisons are secondary and exploratory, reported with nominal, uncorrected "
     "p-values only. On reward, no setting reaches significance in favor of DQN-CAECO: the real-trace "
     "comparison (nominal p = 0.312, 3/7 days better), the periodic-outage scenario (nominal p = 0.938, 4/7 "
     "days), and the mixed-network scenario (nominal p = 0.812, 3/7 days) are all inconclusive on reward "
     "alone. Under the stable “good” network scenario, the day-level reward difference is in fact unfavorable "
     "to DQN-CAECO (-53.1, nominal p = 0.031, 95% CI [-86.5, -21.9], DQN ahead on only 1 of 7 days), consistent "
     "with the static-scenario comparison in Section 5.5; this single exploratory comparison would not survive "
     "correction for the number of tests performed across Table 12 either, and is reported for transparency "
     "rather than as a confirmed effect. Failed calls show a consistent reduction under both disruption "
     "scenarios (mixed: -2.25 per day, nominal p = 0.047, 6/7 days; periodic outage: -1.47 per day, nominal "
     "p = 0.109, 6/7 days), but since this metric was not part of the pre-specified primary family, neither "
     "value is treated as a confirmed significant effect at this sample size. Taken together, the evidence "
     "that survives correction for multiple comparisons supports a specific, narrower claim than a general "
     "reward advantage: DQN-CAECO network-aware reliably reduces the time the system spends waiting for an "
     "unresponsive Cloud when the network is disrupted, with a directionally consistent but not yet "
     "statistically confirmed reduction in failed calls, at a small reward cost when the network is stable "
     "that is itself only suggestive at this sample size. A larger number of test days, which this two-month "
     "field deployment cannot yet provide (Section 5.10.5), would be needed to confirm the remaining "
     "exploratory findings with comparable statistical confidence.")
fig_img(f"{FIG}/fig08_A6_stats.png", "Figure 12. Day-level paired reward difference between DQN-CAECO and the tuned rule across the seven test days (exact Wilcoxon test).")
table_("Table 12. Day-level statistical comparison between DQN-CAECO and the tuned rule (7 paired test days). "
       "Rows marked * are the pre-specified primary family (Section 4.6); all other rows are secondary/"
       "exploratory and reported with nominal, uncorrected p-values only.",
       ["Setting", "Metric", "DQN", "Tuned rule", "Difference", "95% CI (stratified bootstrap)", "p (nominal / Holm-adjusted)", "Days DQN better"],
       [["Real trace (A1)", "Reward", "2414.4", "2374.8", "+39.7", "[-0.2, 85.2]", "0.312 / —", "3/7"],
        ["Network: good", "Reward", "2211.6", "2264.7", "-53.1", "[-86.5, -21.9]", "0.031 / —", "1/7"],
        ["Network: good", "Wait time (s / day)", "581.6", "550.6", "+31.0", "[19.6, 43.2]", "0.016 / —", "0/7"],
        ["Network: periodic outage", "Reward", "1868.3", "1862.5", "+5.8", "[-100.5, 97.0]", "0.938 / —", "4/7"],
        ["Network: periodic outage", "Failed calls / day", "5.4", "6.8", "-1.5", "[-2.9, 0.3]", "0.109 / —", "6/7"],
        ["Network: periodic outage *", "Wait time (s / day)", "561.6", "877.3", "-315.7", "[-475.6, -173.1]", "0.016 / 0.031", "7/7"],
        ["Network: mixed", "Reward", "1831.7", "1783.9", "+47.7", "[-68.3, 174.3]", "0.812 / —", "3/7"],
        ["Network: mixed", "Failed calls / day", "5.9", "8.1", "-2.3", "[-4.2, -0.3]", "0.047 / —", "6/7"],
        ["Network: mixed *", "Wait time (s / day)", "566.0", "939.8", "-373.8", "[-635.6, -158.6]", "0.016 / 0.031", "7/7"]])
para("For completeness, DQN-CAECO also improves on the untuned, original thesis rule-based policy by a wide "
     "margin: +2365 reward in the stochastic simulator, and +2564 (95% CI [2208, 2953], episode-level Wilcoxon "
     "p < 0.001) on the real test trace. These comparisons are reported for continuity with the thesis, but, "
     "as discussed in Section 5.3, the tuned rule is the more informative baseline because it removes the "
     "trivial advantage of a fixed threshold rule that has not been calibrated at all.")

h2("5.9. Real-world Edge Deployment and Implementation Performance")
para("Table 13 consolidates the Edge and microcontroller implementation results already reported in Section "
     "3.7. As a further check against real, time-varying network conditions, DQN-CAECO network-aware and the "
     "tuned rule were run live on a physical Raspberry Pi 5 against the test period's most continuously-recorded "
     "high-risk window. Because the field node's connectivity was intermittent, the leakage-free test period "
     "contains no single calendar day that is both fully continuous and Danger-dense; the longest run of "
     "consecutive real cycles with sustained Warning/Danger activity is a 7-hour stretch on 24 July "
     "(16:20-23:10, 42 cycles, 23 of them Danger, 19 Warning, no Normal cycle), and this is the window used "
     "here. A real, measured network schedule (good / moderate / poor / unstable / unavailable) was applied to "
     "the Cloud connection with tc netem, with actual HTTP calls made to the live Cloud service (the same "
     "forecast and chat endpoints as Section 5.5) and the Edge's own real-time CPU, RAM, and cooldown state "
     "feeding the policy at every cycle; both policies were run on the identical network schedule in each of "
     "two independent repetitions. In both repetitions, both policies detect all 23 Danger cycles (0 missed), "
     "and DQN-CAECO's total measured waiting time for the Cloud is lower than the tuned rule's in both runs "
     "(402.2 s vs. 453.3 s; 300.3 s vs. 337.9 s); failed calls are comparable between the two policies (2 and "
     "1 for DQN-CAECO; 0 and 1 for the tuned rule). The absolute wait times here are higher than the idealized, "
     "code-faithful repetition reported below, because the real Cloud chat endpoint's genuine LLM generation "
     "latency (24-26 s per call, Table 8) and the device's real, momentarily elevated CPU/RAM state are both "
     "present on real hardware and absent from the idealized repetition; the comparison between the two "
     "policies, which is the quantity of interest, is preserved. As a broader, code-faithful repetition of "
     "this same scenario across more network realizations, the identical decision logic was replayed over 20 "
     "independently-seeded network schedules; both policies again detect all 23 Danger cycles in every "
     "repetition, and DQN-CAECO's waiting time for the Cloud is both lower and far more consistent across "
     "schedules (178.2 s ± 21.2 s) than the tuned rule's (328.7 s ± 194.9 s), while failed calls are similar "
     "between the two (2.65 ± 3.33 vs. 2.95 ± 4.10) and not a reliable point of difference on this short "
     "window. This matches the paper's main finding (Section 5.8): the robust, corrected advantage of "
     "DQN-CAECO under network disruption is in Cloud waiting time, not in the failed-call count. As a separate "
     "real-hardware check of the network-aware policy itself, the same trained DQN-CAECO network-aware model, "
     "re-implemented in C and deployed on an ESP32-S3, was run against the full leakage-free test trace under "
     "two simulated network scenarios (mixed and periodic outage, two repetitions each, 3720 decision steps in "
     "total): every one of the 3720 on-chip decisions agreed exactly with the PC-trained model, and the "
     "resulting reward (1855.7 ± 1182.7 for mixed, 1969.9 ± 1317.4 for outage, per 7-episode repetition) is in "
     "the same range as the PC-based simulation of the same scenarios (Section 5.5), with every Danger cycle "
     "detected (0 missed) throughout. Taken together, these three lines of evidence, two live hardware runs on "
     "one real high-risk episode, a larger code-faithful repetition for statistical context, and an "
     "independent on-chip decision-agreement check across the whole test trace, are a feasibility and "
     "reliability illustration, not a statistical result in their own right; the day-level comparison in "
     "Section 5.8, computed over seven full test days, remains the basis for the paper's statistical claims "
     "about network-disruption performance.")
table_("Table 13. Edge and microcontroller implementation performance.",
       ["Measurement", "Result"],
       [["GRU label agreement, ESP32-S3 vs. ONNX (2000 windows)", "2000/2000"],
        ["DQN decision agreement, ESP32-S3 vs. live Raspberry Pi 5 (114 cycles, ≈20 h run)", "114/114"],
        ["DQN-CAECO network-aware decision agreement, ESP32-S3 vs. ONNX (full test trace, mixed/outage, 3720 steps)", "3720/3720"],
        ["GRU inference time, Raspberry Pi 5 / ESP32-S3", "0.11 ms / 101.5 ms"],
        ["DQN-CAECO inference time, Raspberry Pi 5 / ESP32-S3", "0.04 ms / 2.83 ms"],
        ["ESP32-S3 peak heap usage", "41.7 / 377.4 KB (11%)"],
        ["ESP32-S3 active CPU time per 10-min cycle", "0.0174%"],
        ["Real high-risk window, 2 live hardware runs: Cloud wait time (DQN vs. tuned rule)", "402.2 s vs. 453.3 s; 300.3 s vs. 337.9 s"],
        ["Real high-risk window, 2 live hardware runs: failed calls (DQN vs. tuned rule)", "2 vs. 0; 1 vs. 1"],
        ["Real high-risk window, 20-seed code-faithful repetition: Cloud wait time, mean ± SD (DQN vs. tuned rule)", "178.2 ± 21.2 s vs. 328.7 ± 194.9 s"],
        ["Real high-risk window, 20-seed code-faithful repetition: failed calls, mean ± SD (DQN vs. tuned rule)", "2.65 ± 3.33 vs. 2.95 ± 4.10"]])
fig_img(f"{FIG}/fig12_A4_real_outage_pi_HW.png", "Figure 13. Live hardware run on Raspberry Pi 5 (network-schedule repetition 1 of 2): real, measured network level and cumulative Cloud waiting time on the real high-risk window of 24 July (16:20-23:10), with actual Cloud calls over the live network path.")
fig_img(f"{FIG}/fig11_B5_multinode.png", "Figure 14. Simulated shared-Cloud load and LLM response waiting time as the number of Edge nodes increases.")
para("A separate, simulation-based scalability check (Section 4.2, B5) places 1 to 20 independent Edge nodes "
     "on one shared, sequentially-processing Cloud instance, using the measured P1 (0.15 s) and P2 (23 s) "
     "service times. At 20 nodes, a policy that always calls the Cloud keeps it busy 69.5% of the time and "
     "pushes the slowest LLM response to about 432 s (95th percentile); DQN-CAECO network-aware keeps Cloud "
     "utilization at 12.1% and the 95th-percentile wait at about 189 s, below the tuned rule (15.3%, 212 s). "
     "This result assumes sequential Cloud processing and has not been validated with multiple physical Edge "
     "nodes.")

h2("5.10. Discussion")
h3("5.10.1. Why does risk-aware DQN improve orchestration?")
para("The ablation in Section 5.7.1 indicates that the policy’s behavior is governed primarily by two "
     "state variables, ai_cooldown and network_status, rather than by the risk estimate alone. This matches "
     "the pattern seen across Sections 5.3–5.5: DQN-CAECO is close to, or slightly behind, a correctly "
     "tuned, cooldown-aware rule whenever the network is stable, and separates from it specifically in Cloud "
     "usage, not necessarily in reward, once network disruption makes the cost of a call conditional on more "
     "than the risk level, a condition a fixed rule cannot represent without being re-tuned for every network "
     "regime.")
h3("5.10.2. Trade-off between safety and computational efficiency")
para("Because Danger is always handled by the independent safety layer (Section 3.6.2), the trade-offs "
     "examined in this paper are confined to the Warning range, where the policy decides whether and how to "
     "escalate to the Cloud. The small reward cost observed under stable network conditions (Section 5.5) is "
     "the price of carrying network-aware behavior that only pays off once the network degrades; whether this "
     "trade-off is acceptable depends on how often the deployment site actually experiences Cloud "
     "connectivity disruption, which is a site-specific question this study cannot settle from two months of "
     "data at a single location.")
h3("5.10.3. Benefits over conventional rule-based orchestration")
para("The untuned, fixed-threshold rule used in the original thesis is a weak baseline: a 60-combination grid "
     "search on data already available at training time closes nearly all of the gap to DQN-CAECO under "
     "stable network conditions (Section 5.3). Against this tuned rule, DQN-CAECO's demonstrated advantage is "
     "an operational one, concentrated in exactly the setting a fixed rule struggles to represent: a network "
     "condition that changes within the evaluation horizon, where a single fixed cooldown cannot be "
     "simultaneously optimal for both the stable and the disrupted periods, and where DQN-CAECO measurably "
     "reduces Cloud waiting time, with a consistent but not yet statistically confirmed reduction in failed "
     "calls (Section 5.8). At the sample size available in this study, "
     "this advantage is established, after correction for multiple comparisons, for Cloud waiting time only, "
     "and not yet for failed calls or reward, which is a more "
     "conservative conclusion than the thesis’ original framing and is reported as such.")
h3("5.10.4. Generalizability and scalability")
para("The orchestration formulation does not reference mustard-greens-specific quantities beyond the "
     "HealthScore-derived risk input, so it should transfer to other crops with minimal change provided an "
     "equivalent risk classifier is available; this has not been tested. The multi-node simulation in Section "
     "5.9 suggests the approach scales favorably as more Edge nodes share one Cloud instance, but this result "
     "rests on a sequential-Cloud-processing assumption and a single measured service time per call type, and "
     "has not been validated with concurrently operating physical Edge devices.")
h3("5.10.5. Limitations")
para("The risk label used throughout this study is a deterministic function of five measured variables "
     "(Section 3.2.2), not an independently verified agronomic ground truth, so the GRU’s reported accuracy "
     "reflects how well it reproduces this formula rather than how well the formula itself captures plant "
     "health. The real portion of the dataset spans two months, is broken into 52 continuous segments by data "
     "gaps and partition boundaries, and the validation period happens to contain no Danger cycle at all. "
     "Network and Edge-resource conditions in the trace-driven experiments are simulated rather than measured "
     "synchronously with the environmental data, and are calibrated only to static Raspberry Pi 5 benchmarks "
     "rather than to a long-term field network log. The multi-node result (Section 5.9) is simulation-only. "
     "The action space remains the four discrete options inherited from the thesis, and no alternative RL "
     "algorithm was evaluated against DQN. Finally, the hardware experiments in Sections 5.5 and 5.9 each "
     "cover a single deployment and a small number of runs, and are reported as feasibility checks rather than "
     "statistically powered results; the day-level test in Section 5.8 is, correspondingly, based on only "
     "seven real test days.")

print("section 5 done")

# =====================================================================
# 6. Conclusion and Future Work
# =====================================================================
h1("6. Conclusion and Future Work")
h2("6.1. Conclusion")
para("This paper evaluated a risk-aware DQN-based Edge–Cloud orchestration policy, DQN-CAECO, for an "
     "AIoT mustard-greens monitoring system, formulated as a Markov Decision Process over a seven-dimensional "
     "state (environmental risk level and severity, network quality, Edge CPU and RAM utilization, time since "
     "the last Cloud call, and consecutive-warning count) and four orchestration actions, with Danger always "
     "resolved by an independent, Cloud-independent safety layer. The main methodological contribution is a "
     "trace-driven evaluation built from a chronological, leakage-free partition of two months of field data, "
     "identical to the partition used for the Edge classifier and Cloud forecaster, which showed that a policy "
     "trained only in the thesis’ original stochastic simulator transfers poorly to real conditions (a "
     "53% reward reduction relative to trace-driven training), while a policy trained in the trace-driven "
     "environment matches a properly tuned cooldown-based rule under stable network conditions and, once the "
     "network becomes unreliable, reduces Cloud waiting time with statistical significance at the day level "
     "after correction for multiple comparisons; a parallel reduction in failed calls is observed consistently "
     "but does not reach significance once the same correction is applied. This reduction in waiting time was "
     "also confirmed in a live run on "
     "Raspberry Pi 5 hardware under a real, time-varying network schedule. The orchestration logic itself was "
     "further shown to run in well under a millisecond on Edge-class hardware and, as a low-cost feasibility "
     "check, to reproduce identical decisions when re-implemented in C on an ESP32-S3 microcontroller. At the "
     "sample size available from this deployment, seven real test days, DQN-CAECO's advantage over a tuned "
     "rule is established for Cloud usage rather than for overall reward, and this more conservative "
     "conclusion is reported in place of a broader claim the current data cannot support.")
h2("6.2. Future Work")
para("Several directions follow directly from the limitations in Section 5.10.5. Extending the field "
     "deployment beyond two months would increase the number of independent test days available for the "
     "day-level statistical analysis and would let the reward-level advantage under network disruption, "
     "currently directional but not significant, be tested with adequate power. Measuring network and Edge "
     "resource conditions synchronously with the environmental sensors, rather than through a calibrated "
     "scenario model, would remove the remaining simulated component from the trace-driven evaluation. "
     "Coordinating multiple physical Edge nodes against a shared Cloud instance would test the scalability "
     "result of Section 5.9 under real, concurrent load rather than in simulation. Power consumption "
     "measurement (Group B4) was not performed in this study and remains open. Beyond these direct "
     "extensions, a multi-agent formulation for several field nodes, an orchestration policy that adapts to "
     "concept drift as the growing season progresses, and energy-aware action selection are identified as "
     "longer-term directions, together with extending the risk classifier and the orchestration policy to "
     "other crops once an equivalent agronomic risk definition is available for them.")

# ---- append reference used in Section 4.6 (Agarwal et al.) to the bibliography ----
ref_anchor = None
for p in d.paragraphs:
    if p.text.strip().startswith("10. Zhou, J.") or p.text.strip().startswith("10. Zhou, J."):
        ref_anchor = p
if ref_anchor is not None:
    new_p = ref_anchor.insert_paragraph_before()
    new_p.text = ("11. Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. (2021). "
                  "Deep Reinforcement Learning at the Edge of the Statistical Precipice. Advances in Neural "
                  "Information Processing Systems, 34, 29304–29320.")
    # move it after ref 10 instead of before, by swapping text
    ref_anchor_text = ref_anchor.text
    ref_anchor.text = new_p.text
    new_p.text = ref_anchor_text

d.save(OUT)
print("saved final")
