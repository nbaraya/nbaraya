"""Independent check of P01, written from PROTOCOL.md and raw CSVs only (no project code read).

Usage: independent_check.py fit | sens | report
  fit    trains the primary, refit and three-way models; every score vector is checkpointed
  report computes all numbers from the checkpoints and writes the json/csv next to this file
Choices the protocol leaves open: bagging every iteration; seed 7; refit bootstrap seeds 1000+b;
decision = score >= threshold; threshold = smallest fold-9 score giving specificity >= 90%.
"""
import os, sys, ast, json
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, lightgbm as lgb

RAW = "/tmp/claude-0/s/577935697293/scratchpad/raw/s3/"
TMP = "/tmp/claude-0/s/577935697293/scratchpad/p01verify/ckpt/"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"
os.makedirs(TMP, exist_ok=True)
B_REFIT = 20
LAB = ["NORM", "MI", "STTC", "CD", "HYP"]
LEADS = "I II III aVR aVL aVF V1 V2 V3 V4 V5 V6".split()
GLOB = [g + "_Global" for g in ("RR_Mean", "PR_Int", "P_Dur", "QRS_Dur", "QT_Int")]
AMP = lambda waves: [f"{w}_Amp_{l}" for w in waves for l in LEADS]


def load():
    db = pd.read_csv(RAW + "ptbxl/ptbxl_database.csv", index_col="ecg_id")
    st = pd.read_csv(RAW + "ptbxl/scp_statements.csv", index_col=0)
    cls = st.loc[st.diagnostic == 1, "diagnostic_class"].to_dict()
    raw = {k: pd.read_csv(f"{RAW}ptbxlplus/{f}_features.csv", index_col="ecg_id")
           for k, f in (("12SL", "12sl"), ("UniG", "unig"), ("ECGDeli", "ecgdeli"))}
    ids = db.index
    for d in raw.values():
        ids = ids.intersection(d.index)
    ids = ids.sort_values()
    db = db.loc[ids]
    raw = {k: d.loc[ids] for k, d in raw.items()}
    sets = db.scp_codes.map(lambda t: {cls[c] for c in ast.literal_eval(t) if c in cls})
    Y = np.array([[l in s for l in LAB] for s in sets]).astype(int)
    X = {}
    for k in ("12SL", "UniG"):
        d = raw[k]
        f = d[GLOB + AMP(["P", "Q", "R", "S", "ST", "T"])].copy()
        for ax in ("P", "T"):
            r = np.deg2rad(d[f"{ax}_AxisFront_Global"])
            f[ax + "sin"], f[ax + "cos"] = np.sin(r), np.cos(r)
        X[k] = f
    X3 = {k: d[GLOB + AMP(["P", "Q", "R", "S", "T"])] for k, d in raw.items()}
    return db, raw, Y, X, X3


def fitted(X, y, w=None, seed=7):
    p = dict(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8,
             subsample_freq=1, colsample_bytree=0.5, n_jobs=1, random_state=seed, verbose=-1)
    return lgb.LGBMClassifier(**p).fit(X, y)


fitted.params = dict(n_estimators=400, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8,
                     subsample_freq=1, colsample_bytree=0.5, n_jobs=1, random_state=7, verbose=-1)


def score(m, X):
    return m.predict_proba(X)[:, 1]


def cut(scores, y):
    neg = np.sort(scores[y == 0])
    return np.nextafter(neg[int(np.ceil(0.9 * len(neg))) - 1], 2)


def auroc(s, y):
    r = pd.Series(s).rank().to_numpy()
    n1, n0 = y.sum(), (1 - y).sum()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def corruptions(X, rng_perm):
    bad = X.copy()
    bad["QRS_Dur_Global"] /= 1000.0
    return X.iloc[rng_perm], bad


def fit():
    db, raw, Y, X, X3 = load()
    fold = db.strat_fold.to_numpy()
    tr, ca, te = np.where(fold <= 8)[0], np.where(fold == 9)[0], np.where(fold == 10)[0]
    perm = np.random.default_rng(5).permutation(len(te))
    # primary models, then three-way models
    for tag, XX, srcs in (("main", X, ("12SL", "UniG")), ("three", X3, ("12SL", "UniG", "ECGDeli"))):
        for s in srcs:
            for j, l in enumerate(LAB):
                fn = f"{TMP}{tag}_{s}_{l}.npz"
                if os.path.exists(fn):
                    continue
                m = fitted(XX[s].iloc[tr], Y[tr, j])
                rec = dict(cal=score(m, XX[s].iloc[ca]))
                for t in XX:
                    rec["te_" + t] = score(m, XX[t].iloc[te])
                rec["perm"], rec["ms_as_s"] = (score(m, Z) for Z in corruptions(XX[s].iloc[te], perm))
                rec["other_perm"] = score(m, XX["UniG" if s == "12SL" else "12SL"].iloc[te].iloc[perm])
                rec["identity"] = score(m, XX[s].iloc[te].copy())
                np.savez(fn, **rec)
                if tag == "main":
                    m.booster_.save_model(fn[:-3] + "txt")
                print(fn, flush=True)
    pat = db.patient_id.to_numpy()
    uniq, inv = np.unique(pat[tr], return_inverse=True)
    members = np.split(tr[np.argsort(inv, kind="stable")], np.cumsum(np.bincount(inv))[:-1])
    for b in range(B_REFIT):
        g = np.random.default_rng(1000 + b)
        take = np.concatenate([members[i] for i in g.integers(0, len(uniq), len(uniq))])
        for s in ("12SL", "UniG"):
            for j, l in enumerate(LAB):
                fn = f"{TMP}refit{b}_{s}_{l}.npz"
                if os.path.exists(fn):
                    continue
                m = fitted(X[s].iloc[take], Y[take, j], seed=1000 + b)
                np.savez(fn, cal=score(m, X[s].iloc[ca]), te=score(m, X[s].iloc[te]))
        print("refit", b, flush=True)
    print("ALLDONE", flush=True)


def harmonised(raw, X, waves="PT", mask=True):
    """Not in the protocol: P/T amplitude = larger phase in both programs; P measures blank if that program found no P."""
    H = {}
    for k, f in X.items():
        d, f = raw[k], f.copy()
        for w in waves:
            for l in LEADS:
                # 12SL's second T phase (Tp_Amp, hence also T+/T-) is in uV in the released file, the first in mV
                p1, p2 = d[f"{w}_Amp_{l}"].fillna(0), d[f"{w}p_Amp_{l}"].fillna(0)
                if k == "12SL" and w == "T":
                    p2 = p2 / 1000
                f[f"{w}_Amp_{l}"] = np.where(p1.abs() >= p2.abs(), p1, p2)
        if mask:
            f.loc[d.P_Found_Global != 1, ["PR_Int_Global", "P_Dur_Global", "Psin", "Pcos"] + AMP(["P"])] = np.nan
        H[k] = f
    return H


def sens():
    """Sensitivity: (a) harmonised definitions, (b) LightGBM's default of no bagging, (c) another seed."""
    db, raw, Y, X, _ = load()
    fold = db.strat_fold.to_numpy()
    tr, ca, te = fold <= 8, fold == 9, fold == 10
    res = {}
    for name, XX, kw in (("harmonised_P_T_definitions", harmonised(raw, X), {}),
                         ("no_bagging", X, dict(subsample_freq=0)), ("seed_42", X, dict(random_state=42))):
        v = []
        for s, t in (("12SL", "UniG"), ("UniG", "12SL")):
            for j in range(5):
                m = lgb.LGBMClassifier(**{**fitted.params, **kw}).fit(XX[s][tr], Y[tr, j])
                h = cut(score(m, XX[s][ca]), Y[ca, j])
                v.append(((score(m, XX[s][te]) >= h) != (score(m, XX[t][te]) >= h)).mean())
        res[name] = dict(mean_flip=float(np.mean(v)), per_model=[float(x) for x in v])
        print(name, res[name], flush=True)
    json.dump(res, open(TMP + "sens.json", "w"))


def report():
    db, raw, Y, X, X3 = load()
    fold, pat = db.strat_fold.to_numpy(), db.patient_id.to_numpy()
    ca, te = fold == 9, fold == 10
    yc, yt, pt = Y[ca], Y[te], pat[te]
    parts = {"train": pat[fold <= 8], "cal": pat[ca], "test": pt}
    R = {}
    R["cohort"] = dict(
        ecgs=len(db), patients=len(set(pat)), ecgs_excluded=21799 - len(db),
        split={k: dict(ecgs=len(v), patients=len(set(v))) for k, v in parts.items()},
        patient_overlap={f"{a}&{b}": len(set(parts[a]) & set(parts[b]))
                         for a, b in (("train", "cal"), ("train", "test"), ("cal", "test"))},
        patients_in_more_than_one_fold=int((db.groupby("patient_id").strat_fold.nunique() > 1).sum()),
        no_superclass=dict(all=int((Y.sum(1) == 0).sum()), test=int((yt.sum(1) == 0).sum())),
        test_prevalence={l: dict(n=int(yt[:, j].sum()), p=yt[:, j].mean()) for j, l in enumerate(LAB)})

    get = lambda n: np.load(TMP + n + ".npz")
    dirs = (("12SL", "UniG"), ("UniG", "12SL"))
    nb = len([b for b in range(B_REFIT) if all(os.path.exists(f"{TMP}refit{b}_{s}_{l}.npz") for s, _ in dirs for l in LAB)])
    n = te.sum()
    sub, ref, table = np.zeros((n, 10)), np.zeros((n, 10)), {}
    aux = {k: [] for k in ("identity", "perm", "ms_as_s", "other_perm")}
    sg = {k: [] for k in aux}
    acc = {}
    for k, (s, t) in enumerate(dirs):
        for j, l in enumerate(LAB):
            f, y = get(f"main_{s}_{l}"), yt[:, j]
            h = cut(f["cal"], yc[:, j])
            nat, swp = f["te_" + s], f["te_" + t]
            d0, d1 = nat >= h, swp >= h
            c = 5 * k + j
            sub[:, c] = d0 != d1
            for b in range(nb):
                q = get(f"refit{b}_{s}_{l}")
                ref[:, c] += ((q["te"] >= cut(q["cal"], yc[:, j])) != d0) / nb
            for a in aux:
                aux[a].append(((f[a] >= h) != d0).mean())
            r = dict(threshold=h, cal_specificity=(f["cal"][yc[:, j] == 0] < h).mean(),
                     flip=sub[:, c].mean(), refit_flip=ref[:, c].mean(),
                     flips_to_positive=(~d0 & d1).mean(), flips_to_negative=(d0 & ~d1).mean(),
                     auroc_native=auroc(nat, y), auroc_sub=auroc(swp, y),
                     sens_native=d0[y == 1].mean(), sens_sub=d1[y == 1].mean(),
                     spec_native=1 - d0[y == 0].mean(), spec_sub=1 - d1[y == 0].mean())
            table[f"{s}->{t}|{l}"] = r
    d = sub.mean(1) - ref.mean(1)
    _, inv = np.unique(pt, return_inverse=True)
    size, tot = np.bincount(inv), np.array([np.bincount(inv, w) for w in (sub.mean(1), ref.mean(1), d)])
    g = np.random.default_rng(99)
    bs = np.empty((2000, 3))
    for b in range(2000):
        i = g.integers(0, len(size), len(size))
        bs[b] = tot[:, i].sum(1) / size[i].sum()
    ci = np.percentile(bs, [2.5, 97.5], axis=0).T.tolist()
    mean = lambda key: float(np.mean([r[key] for r in table.values()]))
    R["primary"] = dict(n_refits=nb, substitution_flip=sub.mean(), substitution_ci=ci[0], refit_flip=ref.mean(),
                        refit_ci=ci[1], excess=d.mean(), excess_ci=ci[2],
                        by_direction={f"{s}->{t}": dict(sub=sub[:, 5*k:5*k+5].mean(), refit=ref[:, 5*k:5*k+5].mean())
                                      for k, (s, t) in enumerate(dirs)}, per_label=table)
    R["performance"] = {k: mean(k) for k in ("auroc_native", "auroc_sub", "sens_native", "sens_sub", "spec_native", "spec_sub")}
    R["performance"]["by_direction"] = {
        f"{s}->{t}": {k: float(np.mean([table[f'{s}->{t}|{l}'][k] for l in LAB])) for k in
                      ("auroc_native", "auroc_sub", "sens_native", "sens_sub", "spec_native", "spec_sub")} for s, t in dirs}

    # conventional criteria, all ECGs
    def crit(D):
        qtc = D.QT_Int_Global / np.sqrt(D.RR_Mean_Global / 1000)
        depth = D.S_Amp_V1.clip(upper=0).abs()
        sok = depth + D[["R_Amp_V5", "R_Amp_V6"]].max(axis=1)
        v = {"QRS>=120": (D.QRS_Dur_Global, 120), "PR>200": (D.PR_Int_Global, 200.0001), "QTcB>=460": (qtc, 460),
             "QTcB>=500": (qtc, 500), "Sokolow>=3.5mV": (sok, 3.5 - 1e-9)}
        return {k: (x >= c).where(x.notna()) for k, (x, c) in v.items()}
    A, B = crit(raw["12SL"]), crit(raw["UniG"])
    R["criteria"] = {}
    for k in A:
        ok = A[k].notna() & B[k].notna()
        a, b = A[k][ok].astype(bool), B[k][ok].astype(bool)
        R["criteria"][k] = dict(n_both=int(ok.sum()), pos_12SL=int(a.sum()), pos_UniG=int(b.sum()), both=int((a & b).sum()),
                                discordant=int((a != b).sum()), discordant_pct=100 * (a != b).mean(),
                                discordant_pct_of_either_positive=100 * (a != b).sum() / (a | b).sum(),
                                discordant_pct_missing_as_negative=100 * (A[k].eq(True) != B[k].eq(True)).mean())
    R["S_V1_sign"] = {k: dict(neg=float((raw[k].S_Amp_V1 < 0).mean()), zero=float((raw[k].S_Amp_V1 == 0).mean()),
                              pos=float((raw[k].S_Amp_V1 > 0).mean())) for k in raw}

    # three-way
    R["three_way"] = {}
    for s in X3:
        for t in X3:
            if s != t:
                v = []
                for j, l in enumerate(LAB):
                    f = get(f"three_{s}_{l}")
                    h = cut(f["cal"], yc[:, j])
                    v.append((((f["te_" + s] >= h) != (f["te_" + t] >= h)).mean(), auroc(f["te_" + s], yt[:, j]), auroc(f["te_" + t], yt[:, j])))
                v = np.array(v)
                R["three_way"][f"{s}->{t}"] = dict(flip=v[:, 0].mean(), per_label=dict(zip(LAB, v[:, 0].tolist())),
                                                   auroc_native=v[:, 1].mean(), auroc_sub=v[:, 2].mean())
    R["controls"] = {k: dict(mean=float(np.mean(v)), max=float(np.max(v)), per_model=[float(x) for x in v]) for k, v in aux.items()}

    # unit error added on top of the substitution: must raise flips above the plain substitution rate
    extra = []
    for s, t in dirs:
        bad = corruptions(X[t][te], np.arange(n))[1]
        for j, l in enumerate(LAB):
            f = get(f"main_{s}_{l}")
            h = cut(f["cal"], yc[:, j])
            p = lgb.Booster(model_file=f"{TMP}main_{s}_{l}.txt").predict(bad)
            extra.append(((p >= h) != (f["te_" + s] >= h)).mean())
    R["controls"]["substitution_plus_ms_as_s"] = dict(mean=float(np.mean(extra)), max=float(np.max(extra)), per_model=[float(x) for x in extra])
    if os.path.exists(TMP + "sens.json"):
        R["sensitivity_not_in_protocol"] = json.load(open(TMP + "sens.json"))

    # worked examples: one clean flip per label, seeded choice, plus the numbers needed to redo the decision
    rows, g, ids, used = [], np.random.default_rng(3), db.index[te].to_numpy(), set()
    for j, l in enumerate(LAB):
        s, t = dirs[j % 2]
        k, f = j % 2, get(f"main_{s}_{l}")
        h = table[f"{s}->{t}|{l}"]["threshold"]
        i = next(i for i in g.permutation(np.where(sub[:, 5 * k + j] == 1)[0]) if i not in used)
        used.add(i)
        e = ids[i]
        r = dict(ecg_id=e, patient_id=pt[i], label=l, true_label=yt[i, j], model_trained_on=s, substituted=t, threshold=h,
                 risk_native=f["te_" + s][i], risk_substituted=f["te_" + t][i],
                 decision_native=int(f["te_" + s][i] >= h), decision_substituted=int(f["te_" + t][i] >= h),
                 scp_codes=db.scp_codes[e], ecg_file=db.filename_hr[e])
        for c in GLOB + ["P_AxisFront_Global", "T_AxisFront_Global", "R_Amp_V5", "R_Amp_V6", "S_Amp_V1", "ST_Amp_V2", "T_Amp_V5"]:
            for a in ("12SL", "UniG"):
                r[f"{c}_{a}"] = raw[a].at[e, c]
        rows.append(r)
    pd.DataFrame(rows).to_csv(OUT + "worked_examples.csv", index=False)
    json.dump(R, open(OUT + "independent_results.json", "w"), indent=1, default=float)
    print(json.dumps(R, indent=1, default=float))


if __name__ == "__main__":
    {"fit": fit, "sens": sens, "report": report}[sys.argv[1]]()
