"""Separately written check. Shares no code with 04_Code except where a function is itself being tested. Usage: independent_check.py WORKDIR"""
import os
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import sys, csv, json, collections, math
import numpy as np
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); RES = f"{HERE}/../05_Results"; out = {}
rows = [r for r in csv.DictReader(open(f"{W}/raw/diabetic_data.csv")) if r["discharge_disposition_id"] not in {"11", "13", "14", "19", "20", "21"}]
pts = np.unique([int(r["patient_nbr"]) for r in rows]); dev = set(np.random.default_rng(15).choice(pts, int(round(.15*len(pts))), replace=False).tolist())
rows = sorted((r for r in rows if int(r["patient_nbr"]) not in dev), key=lambda r: (int(r["patient_nbr"]), int(r["encounter_id"])))
pid = [int(r["patient_nbr"]) for r in rows]; y = [int(r["readmitted"] == "<30") for r in rows]; ev = sorted(set(pid)); coh = json.load(open(f"{RES}/cohort.json"))
out["cohort"] = dict(encounters=len(rows), patients=len(ev), positive_patients=len({p for p, a in zip(pid, y) if a}), matches=bool(len(rows) == coh["encounters"] and len(ev) == coh["patients"] and len({p for p, a in zip(pid, y) if a}) == coh["positive_patients"]))
def fold_of(rep): r = np.random.default_rng(1000+rep).permutation(len(ev)) % 5; return dict(zip(ev, r.tolist()))
def evaluate(score, pid, y, fold, policy, budget=.1):
    """Plain loops: list the flagged encounters one fold at a time."""
    found = set(); flags = 0
    for k in range(5):
        by = collections.OrderedDict()
        for j, p in enumerate(pid):
            if fold[p] == k: by.setdefault(p, []).append(j)
        n = sum(map(len, by.values())); K = int(round(budget*n))
        if policy == "all": chosen = sorted((j for v in by.values() for j in v), key=lambda j: -score[j])[:K]
        else:
            top = sorted(by, key=lambda p: -max(score[j] for j in by[p]))[:K]; cut = max(score[j] for j in by[top[-1]]); chosen = [next(j for j in by[p] if score[j] >= cut) for p in top]
        flags += len(chosen); found |= {pid[j] for j in chosen if y[j]}
    return len(found), flags
pos = len({p for p, a in zip(pid, y) if a}); Y = {(r["config"], r["learner"], r["arm"], r["policy"], r["budget"], r["metric"]): float(r["est"]) for r in csv.DictReader(open(f"{RES}/yield.csv"))}
rec = {}
for l in ("logit", "boost"):
    for a in ("encounter", "equal"):
        S = np.load(f"{W}/scores/main_{l}_{a}.npy")
        for pol in ("all", "first"): v = [evaluate(S[r].tolist(), pid, y, fold_of(r), pol)[0]/pos for r in range(len(S))]; rec[f"{l}_{a}_{pol}"] = dict(recomputed=float(np.mean(v)), reported=Y[("main", l, a, pol, "10", "found")])
out["rescored"] = rec; out["rescored_max_abs_difference"] = max(abs(v["recomputed"]-v["reported"]) for v in rec.values())
# refit: own design matrix (one-hot of every level seen 300 times) and own Newton solver, repeats 0 and 1
num = ["time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications", "number_diagnoses"]; cat = ["race", "admission_type_id", "admission_source_id", "discharge_disposition_id", "medical_specialty", "A1Cresult", "max_glu_serum", "insulin", "metformin", "change", "diabetesMed", "glipizide", "glyburide", "pioglitazone", "rosiglitazone", "glimepiride", "repaglinide", "gender"]
def group(c):
    if c == "?": return "?"
    if c[0] in "VE": return "o"
    v = int(float(c)); T = {250: "dm", 785: "ci", 786: "re", 787: "di", 788: "ge"}
    return T.get(v) or ("ci" if 390 <= v <= 459 else "re" if 460 <= v <= 519 else "di" if 520 <= v <= 579 else "in" if 800 <= v <= 999 else "mu" if 710 <= v <= 739 else "ge" if 580 <= v <= 629 else "ne" if 140 <= v <= 239 else "o")
cols = [[float(r[c]) for r in rows] for c in num]
for c in ("number_inpatient", "number_emergency", "number_outpatient"): z = [int(r[c]) for r in rows]; cols += [[math.log(1+v) for v in z], [float(v > 0) for v in z]]
age = [int(r["age"][1:].split("-")[0])/10 for r in rows]; cols += [age, [(a-6)**2 for a in age]]
for c in cat+["diag_1", "diag_2", "diag_3"]:
    v = [group(r[c]) if c.startswith("diag") else r[c] for r in rows]; cnt = collections.Counter(v)
    for lev, m in cnt.most_common()[1:]:
        if m >= 300: cols.append([float(q == lev) for q in v])
X = np.array(cols).T; ya = np.array(y, float); pa = np.array(pid)
def newton(X, y, w):
    X = np.c_[np.ones(len(X)), X]; b = np.zeros(X.shape[1]); R = np.eye(len(b)); R[0, 0] = 0
    for _ in range(12): p = 1/(1+np.exp(-X@b)); b += np.linalg.solve((X*(w*p*(1-p))[:, None]).T@X+R, X.T@(w*(y-p))-R@b)
    return b
ref = {}
for rep in (0, 1):
    fo = fold_of(rep); f = np.array([fo[p] for p in pid])
    for a in ("encounter", "equal"):
        s = np.zeros(len(ya))
        for k in range(5):
            tr = f != k; c = collections.Counter(pa[tr].tolist()); w = np.array([1/c[p] if a == "equal" else 1. for p in pa[tr].tolist()]); w *= tr.sum()/w.sum(); mu, sd = X[tr].mean(0), X[tr].std(0)+1e-9; b = newton((X[tr]-mu)/sd, ya[tr], w); s[~tr] = b[0]+((X[~tr]-mu)/sd)@b[1:]
        S = np.load(f"{W}/scores/main_logit_{a}.npy")[rep]; ref[f"{a}_{rep}"] = dict(refit={q: evaluate(s.tolist(), pid, y, fo, q)[0]/pos for q in ("all", "first")}, study={q: evaluate(S.tolist(), pid, y, fo, q)[0]/pos for q in ("all", "first")}, score_rank_correlation=float(np.corrcoef(s.argsort().argsort(), S.argsort().argsort())[0, 1]))
out["refit"] = ref
# known answers, null and broken cases for the study's scoring class
sys.path.insert(0, f"{HERE}/../04_Code"); from common import Fold, weights, RandomIntercept
P = np.array([1, 1, 1, 2, 2, 3, 4, 5, 5, 5]); Yk = np.array([1, 1, 0, 0, 1, 1, 0, 0, 0, 0]); s = np.array([.9, .8, .7, .6, .65, .5, .1, .2, .3, .05]); F = Fold(s, P, Yk)
one = np.ones(5, int); out["known"] = dict(all_3flags=int(F.primary("all", .3)[0]) == 1, first_3flags=int(F.primary("first", .3)[0]) == 2, denominator=int(F.primary("all", .3)[1]) == 3, first_flag_rows=np.flatnonzero(F.flags("first", .3)).tolist() == [0, 3, 5] or np.flatnonzero(F.flags("first", .3)).tolist(), weights_equal=np.allclose(np.bincount(P, weights("equal", P, Yk))[1:], 2), weights_one_random=bool((np.bincount(P, weights("one_random", P, Yk, 3) > 0)[1:] == 1).all()))
fo = fold_of(0); r = np.random.default_rng(3); m = collections.Counter(p for p, a in zip(pid, y) if a); sims = [evaluate(r.random(len(pid)).tolist(), pid, y, fo, "all")[0]/pos for _ in range(5)]
out["null_random_scores"] = dict(found=float(np.mean(sims)), expected=float(np.mean([1-.9**v for v in m.values()]))); perfect = [a+u for a, u in zip(y, r.random(len(y))*.1)]
out["perfect_scores"] = dict(found_all=evaluate(perfect, pid, y, fo, "all")[0]/pos, found_first=evaluate(perfect, pid, y, fo, "first")[0]/pos, ceiling=1.0)
nn = collections.Counter(pid); leak = np.array([nn[p] for p in pid])+r.random(len(pid))*.5; out["broken_total_encounters_as_score"] = dict(found_all=evaluate(leak.tolist(), pid, y, fo, "all")[0]/pos, found_first=evaluate(leak.tolist(), pid, y, fo, "first")[0]/pos, note="future count of encounters used as the score: must look unlike any study arm")
g = r.normal(size=8000)*1.; q = np.repeat(np.arange(8000), 4); x = r.normal(size=(32000, 2)); yy = (r.random(32000) < 1/(1+np.exp(1.5-x[:, 0]-g[q]))).astype(int); M = RandomIntercept().fit(x, yy, pid=q); out["random_intercept_recovery"] = dict(sd=M.sigma, sd_true=1., slope=float((M.b[1:]/M.sd)[0]), slope_true=1.)
json.dump(out, open(f"{RES}/validation.json", "w"), indent=1); print(json.dumps(out, indent=1))
