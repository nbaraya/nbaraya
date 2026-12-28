"""Out-of-fold predictions for every configuration, learner, arm and repeat (5-fold, split by patient; development patients removed). One file per part; finished parts are skipped.
Usage: 01_score.py WORKDIR [config ...]"""
import sys, json, time
from common import *
W = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "05_Results"); os.makedirs(f"{W}/scores", exist_ok=True)
A6 = ["encounter", "equal", "cap2", "one_random", "first", "positive_once"]
CONFIG = dict(main=(10, [("logit", a) for a in A6+["random_intercept", "resample20"]]+[("boost", a) for a in A6]),
  nohist=(5, [("logit", a) for a in ("encounter", "equal", "cap2", "one_random")]+[("boost", a) for a in ("encounter", "equal")]),
  keepdeath=(5, [("logit", "encounter"), ("logit", "equal")]), shuffled=(10, [("logit", "encounter"), ("logit", "equal"), ("boost", "encounter"), ("boost", "equal")]))
def data(cfg):
    M, X = prepare(load(W), exclude=cfg != "keepdeath"); k = ~np.isin(M.pid, dev_split(prepare_pids())); M, X = M[k].reset_index(drop=True), X[k].reset_index(drop=True)
    if cfg == "nohist": X = X[[c for c in X if not any(c.startswith(h) for h in HISTORY)]]
    if cfg == "shuffled":      # patient labels dealt out again at random: same cluster sizes, no link between encounters
        r = np.random.default_rng(99); M["pid"] = r.permutation(M.pid.to_numpy()); o = np.lexsort((r.random(len(M)), M.pid)); M, X = M.iloc[o].reset_index(drop=True), X.iloc[o].reset_index(drop=True); M["n"] = M.groupby("pid").eid.transform("size"); M["k"] = M.groupby("pid").cumcount()
    return M, X
_P = None
def prepare_pids():     # the development sample is defined once, on patients left after the exclusions
    global _P
    if _P is None: d = load(W); _P = d.patient_nbr[~d.discharge_disposition_id.isin(NO_FOLLOWUP)].to_numpy()
    return _P
def main():
    for cfg in sys.argv[2:] or CONFIG:
        R, jobs = CONFIG[cfg]; M, X = data(cfg); M.to_pickle(f"{W}/scores/{cfg}_meta.pkl"); V = X.to_numpy(float); y, p = M.y.to_numpy(), M.pid.to_numpy(); print(cfg, V.shape, y.mean(), flush=True)
        if cfg == "main": json.dump(cohort(M, X), open(f"{OUT}/cohort.json", "w"), indent=1)
        for learner, arm in jobs:
            fn = f"{W}/scores/{cfg}_{learner}_{arm}.npy"
            if os.path.exists(fn): continue
            t = time.process_time(); S = np.zeros((R, len(y))); sig = []
            for rep in range(R):
                f = folds(p, rep)
                for k in range(5):
                    tr, te = f != k, f == k; seed = 10*rep+k
                    if arm == "resample20": S[rep, te] = np.mean([Logit().fit(V[tr], y[tr], weights("one_random", p[tr], y[tr], 100000+1000*seed+j)).predict(V[te]) for j in range(20)], 0); continue
                    if arm == "random_intercept": m = RandomIntercept().fit(V[tr], y[tr], pid=p[tr]); sig.append(m.sigma); assert m.opt.success, m.opt.message
                    else: m = (Logit() if learner == "logit" else Boost()).fit(V[tr], y[tr], weights(arm, p[tr], y[tr], seed))
                    S[rep, te] = m.predict(V[te])
            np.save(fn, S); print(cfg, learner, arm, round(time.process_time()-t), "cpu s", flush=True)
            if sig: json.dump(dict(sd_mean=float(np.mean(sig)), sd_range=[min(sig), max(sig)]), open(f"{OUT}/random_intercept.json", "w"), indent=1)
def cohort(M, X):
    d = load(W); ex = d.discharge_disposition_id.isin(NO_FOLLOWUP); s = d.sort_values(["patient_nbr", "encounter_id"]); g = s.groupby("patient_nbr"); last = ~s.duplicated("patient_nbr", keep="last"); size = g.encounter_id.transform("size")
    ag = s.age.str.extract(r"\[(\d+)")[0].astype(int).groupby(s.patient_nbr).diff().dropna(); q = M.groupby("pid").agg(n=("y", "size"), pos=("y", "sum")); dead = s.discharge_disposition_id.isin([11, 19, 20, 21])
    st = [dict(stratum=f"{a}" if a == b else (f"{a}+" if b == 99 else f"{a}-{b}"), patients=int(((q.n >= a) & (q.n <= b)).sum()), encounters=int(q.n[(q.n >= a) & (q.n <= b)].sum()), positive_patients=int(((q.n >= a) & (q.n <= b) & (q.pos > 0)).sum()), rate=float(M.y[(M.n >= a) & (M.n <= b)].mean())) for a, b in STRATA]
    return dict(all_encounters=len(d), all_patients=int(d.patient_nbr.nunique()), excluded_encounters=int(ex.sum()), after_encounters=int((~ex).sum()), after_patients=int(d.patient_nbr[~ex].nunique()), dev_patients=len(dev_split(prepare_pids())), encounters=len(M), patients=len(q), predictors=X.shape[1], positives=int(M.y.sum()), positive_patients=int((q.pos > 0).sum()), rate=float(M.y.mean()), patient_rate=float((M.y/M.n).sum()/len(q)),
      multi_patients=float((q.n > 1).mean()), multi_encounters=float((M.n > 1).mean()), max_encounters=int(q.n.max()), positive_patients_two_or_more=int((q.pos > 1).sum()), strata=st,
      order=dict(age_falls=int((ag < 0).sum()), age_rises=int((ag > 0).sum()), rate_nonlast=float((s.readmitted[~last] == "<30").mean()), rate_last_of_several=float((s.readmitted[last & (size > 1)] == "<30").mean()), rate_single=float((s.readmitted[size == 1] == "<30").mean()), no_label_nonlast=float((s.readmitted[~last] == "NO").mean()), death_not_last=int((dead & ~last).sum()), deaths=int(dead.sum())))
main()
