"""Post hoc: (1) what the prior-year counts add, (2) make-up of the simulated populations, (3) counts behind the policy result. Planned but not in 02_evaluate.py: (4) patient-averaged sensitivity. Usage: 04b_extra.py WORKDIR"""
import sys, json, importlib
sys.argv = sys.argv[:2]+["1000"]; from common import *
ev = importlib.import_module("02_evaluate"); sim = importlib.import_module("03_simulation"); o = dict(history={}, simulated={})
for l in ("logit", "boost"):
    for pol in ("all", "first"): a, b = (np.load(f"{ev.W}/boot/{c}_{l}_encounter_{pol}_0.1_1000.npz") for c in ("main", "nohist")); o["history"][f"{l}_{pol}"] = ev.summ(a["pt"][:5, 0]-b["pt"][:, 0], a["bt"][:, 0]-b["bt"][:, 0])
for s in ("S2", "S3"):
    r = np.random.default_rng([15, 1, int(s[1])]); N = 100000; r2 = np.random.default_rng([15, 1, int(s[1])]); r2.normal(size=N); z = r2.random(N) < (.07 if s == "S2" else .2); i, X, y = sim.draw(s, N, r); n = np.bincount(i, minlength=N); pos = np.bincount(i, y, N) > 0
    o["simulated"][s] = dict(frequent_share_patients=float(z.mean()), frequent_share_encounters=float(n[z].sum()/n.sum()), frequent_share_positive_patients=float((pos & z).sum()/pos.sum()), encounters_per_frequent=float(n[z].mean()))
Y = pd.read_csv(f"{ev.OUT}/yield.csv"); q = Y[(Y.config == "main") & (Y.learner == "logit") & (Y.arm == "encounter") & (Y.budget == 10) & (Y.metric == "found")].set_index("policy"); o["counts"] = dict(gain=float(q.found_n["first"]-q.found_n["all"]), flags=float(q["flags"]["all"]))
o["patient_averaged_sensitivity"] = {}       # planned secondary outcome: mean over readmitted patients of the share of their positive encounters that were flagged
for arm in ("encounter", "equal"):
    FF, N, R = ev.fold_objects("main", "logit", arm)
    for pol in ("all", "first"):
        v = np.zeros((R, 2))
        for F in FF: h = F.flags(pol, .1); a = np.bincount(F.i, F.y, len(F.n)); b = np.bincount(F.i, h*F.y, len(F.n)); v[F.rep] += [(b[a > 0]/a[a > 0]).sum(), (a > 0).sum()]
        o["patient_averaged_sensitivity"][f"{arm}_{pol}"] = float((v[:, 0]/v[:, 1]).mean())
json.dump(o, open(f"{ev.OUT}/extra.json", "w"), indent=1); print(json.dumps(o, indent=1))
