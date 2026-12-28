"""Counts and ranges quoted in the text. Usage: 06_summary.py RUNS RESULTS"""
import sys, json, glob, numpy as np, pandas as pd
RUNS, R = sys.argv[1:3]; E = pd.read_csv(R + "/equivalence.csv"); a = E[(E.reference == "tuned") & (E.tune == "tuned")]; o = {}
def tab(m, met="auc"): return a[(a.method == m) & (a.metric == met)]
f = tab("fresh1"); o["fresh1"] = dict(cells=len(f), covered=int(((f.two_lo <= f.n) & ((f.two_hi >= f.n) | (f.two_hi_c > 0))).sum()), ratio_min=float((f.extra / f.n).min()), ratio_max=float((f.extra / f.n).max()), ratio_median=float((f.extra / f.n).median()))
for m in ("cart5", "cart5w", "cartcv", "copula5", "smote", "smotep", "duplicate", "weight", "cartbal", "external5", "permuted5"):
    for met in ("auc", "logloss_c"):
        t = tab(m, met); u = t[t.n == 500]; r = t.extra / t.n; o.setdefault(m, {})[met] = dict(cells=len(t), above0=int((t.two_lo > 0).sum()), below0=int((t.two_hi < 0).sum()), ratio_min=float(r.min()), ratio_max=float(r.max()), ratio_median=float(r.median()), min500=float(u.extra.min()), max500=float(u.extra.max()), censored=int((t.cens != 0).sum()))
P = pd.read_csv(R + "/performance.csv"); g = P[(P.n == 500) & (P.tune == "tuned")]; h = g[g.method.isin(["weight", "smote", "smotep", "cartbal"])]; o["balanced_mean_pred"] = [float(h[h.dataset == d].mean_pred.agg(s)) for d in ("icu", "diabetes") for s in ("min", "max")]
o["cpu_minutes_main"] = float(sum(np.load(x)["sec"] for x in glob.glob(RUNS + "/*.npz")) / 60); d = E[(E.metric == "auc") & (E.reference == "default") & (E.n == 500)]
o["default500"] = {f"{x}_{l}": {k: {c: float(q[c]) for c in ("diff", "diff_lo", "diff_hi", "extra", "two_lo", "two_hi")} for k, q in (("synthetic", d[(d.dataset == x) & (d.learner == l) & (d.tune == "default") & (d.method == "cart5")].iloc[0]), ("tuning", d[(d.dataset == x) & (d.learner == l) & (d.tune == "tuned") & (d.method == "real")].iloc[0]))} for x in ("icu", "diabetes") for l in ("lr", "gb")}
i = json.load(open(R + "/independent.json"))["A"]; o["independent_max_diff"] = max(abs(v["extra"] - v["study_extra"]) for v in i.values()); o["independent_max_limit_diff"] = max(max(abs(v["lo"] - v["study_lo"]), abs(v["hi"] - v["study_hi"])) for v in i.values())
json.dump(o, open(R + "/summary.json", "w"), indent=1); print(json.dumps(o, indent=1))
