import os, json
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = f"{H}/../05_Results"; O = f"{H}/../07_Figures"; plt.rcParams.update({"font.size": 8.5, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none", "pdf.fonttype": 42})
BL, OR, GR = "#0072B2", "#D55E00", "#666666"; Y = pd.read_csv(f"{R}/yield.csv")
def get(m, **k): q = Y[(Y.metric == m)]; return q[np.logical_and.reduce([q[a] == b for a, b in k.items()])].iloc[0]
def save(f, n): [f.savefig(f"{O}/{n}.{e}", dpi=300, bbox_inches="tight", **({"pil_kwargs": {"compression": "tiff_lzw"}} if e == "tiff" else {})) for e in ("pdf", "svg", "png", "tiff")]
LAB = dict(equal="Equal patients (1/n)", cap2="Capped at 2 encounters", one_random="One random encounter", resample20="Average of 20 one-encounter models", random_intercept="Random patient intercept", first="First encounter only", positive_once="Readmitted patients count once*")
f, ax = plt.subplots(1, 2, figsize=(7.2, 3.5), sharey=True, sharex=True, layout="constrained")
for a, pol, t in zip(ax, ("all", "first"), ("a  Repeated flags allowed", "b  At most one flag per patient")):
    a.axvspan(-1, 1, color="#eeeeee", zorder=0); a.axvline(0, color=GR, lw=.8)
    for i, arm in enumerate(LAB):
        for l, c, mk, dy in (("logit", BL, "o", -.14), ("boost", OR, "s", .14)):
            q = Y[(Y.config == "main") & (Y.learner == l) & (Y.arm == arm) & (Y.policy == pol) & (Y.budget == 10) & (Y.metric == "found")]
            if len(q): q = q.iloc[0]; a.plot([100*q.diff_enc_lo, 100*q.diff_enc_hi], [i+dy]*2, color=c, lw=1.5); a.plot(100*q.diff_enc, i+dy, mk, color=c, ms=4.5, label={"logit": "Logistic regression", "boost": "Gradient boosting"}[l] if i == 0 else None)
    a.set_title(t, loc="left", fontsize=8.5, fontweight="bold"); a.set_yticks(range(len(LAB)), LAB.values())
ax[0].invert_yaxis(); f.supxlabel("Difference from encounter weighting in patients found (percentage points)", fontsize=8.5); f.legend(*ax[0].get_legend_handles_labels(), loc="outside upper right", ncol=2, frameon=False); save(f, "figure1"); plt.close(f)
f, ax = plt.subplots(1, 2, figsize=(7.2, 3.2), layout="constrained", gridspec_kw=dict(width_ratios=[1.7, 1])); ST = ["found_n1", "found_n2", "found_n3_4", "found_n5plus"]; a = ax[0]
for j, (arm, pol, c, h, lb) in enumerate((("encounter", "all", BL, None, "Encounter weights, repeated flags"), ("equal", "all", "#8CC5E8", None, "Equal-patient weights, repeated flags"), ("encounter", "first", OR, None, "Encounter weights, one flag per patient"))):
    q = [get(s, config="main", learner="logit", arm=arm, policy=pol, budget=10) for s in ST]; x = np.arange(4)+(j-1)*.27; v = np.array([100*r.est for r in q]); a.bar(x, v, .25, color=c, label=lb); a.errorbar(x, v, [[100*(r.est-r.lo) for r in q], [100*(r.hi-r.est) for r in q]], fmt="none", ecolor="#222222", lw=.9, capsize=2)
C = json.load(open(f"{R}/cohort.json"))["strata"]; a.set_xticks(range(4), [f"{s['stratum'].replace('-', ' to ').replace('5+', '5 or more')}\n({s['positive_patients']:,})" for s in C]); a.set_xlabel("Encounters per patient (readmitted patients)"); a.set_ylabel("Readmitted patients found (%)"); a.set_ylim(0, 72); a.legend(frameon=False, loc="upper left", fontsize=7.5); a.set_title("a  By number of encounters", loc="left", fontsize=8.5, fontweight="bold")
a = ax[1]; Q = json.load(open(f"{R}/posthoc.json"))["cap_k"]; e = get("found", config="main", learner="logit", arm="encounter", policy="all", budget=10); pp = get("ppv", config="main", learner="logit", arm="encounter", policy="all", budget=10); xs = [100*Q[k]["ppv"] for k in "123"]+[100*pp.est]; ys = [100*Q[k]["found"] for k in "123"]+[100*e.est]
a.plot(xs, ys, "-", color=GR, lw=1); a.plot(xs, ys, "o", color=BL, ms=5)
for x, yv, t, off, ha in zip(xs, ys, ("1 flag", "2 flags", "3 flags", "No limit"), ((0, -13), (6, 3), (6, 3), (0, -13)), ("center", "left", "left", "center")): a.annotate(t, (x, yv), off, textcoords="offset points", fontsize=8, ha=ha)
a.set_xlim(19.5, 27.5); a.set_ylim(19.5, 23.5); a.set_xlabel("Flags followed by readmission (%)"); a.set_ylabel("Readmitted patients found (%)"); a.set_title("b  Limit on flags per patient", loc="left", fontsize=8.5, fontweight="bold"); save(f, "figure2"); plt.close(f)
S = json.load(open(f"{R}/simulation.json")); f, a = plt.subplots(figsize=(6.4, 2.6), layout="constrained"); a.axvline(0, color=GR, lw=.8)
T = dict(S0="S0  Number of encounters unrelated to risk", S1="S1  Hidden risk raises both,\nsame predictor effects", S2="S2  Different effects; 7% of patients\nsupply most encounters", S3="S3  Different effects; frequent attenders\nare half of readmitted patients")
for i, s in enumerate(T):
    for pol, c, mk, dy in (("all", BL, "o", -.13), ("first", OR, "s", .13)): d = S[s][pol]["equal"]; a.plot([100*x for x in d["mc_ci"]], [i+dy]*2, color=c, lw=1.5); a.plot(100*d["diff"], i+dy, mk, color=c, ms=4.5, label={"all": "Repeated flags allowed", "first": "At most one flag per patient"}[pol] if i == 0 else None)
a.set_yticks(range(4), T.values()); a.invert_yaxis(); a.set_xlabel("Equal-patient minus encounter weighting:\npatients found (percentage points)"); a.legend(frameon=False, loc="lower right", fontsize=7.5); save(f, "figure3")
