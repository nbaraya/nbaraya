"""Analyses added after the protocol's results were seen (post hoc; logged in PROTOCOL.md). Usage: 04_posthoc.py WORKDIR [refits]
1 refit: bootstrap patients AND refit the models. 2 flags: how often first and repeat flags are right. 3 prior_use: ranking by prior-year admissions, no model. 4 cap_k: at most k flags per patient."""
import sys, json, importlib
sys.argv = sys.argv+["60"]*(len(sys.argv) < 3); R0 = int(sys.argv[2]); sys.argv = sys.argv[:2]+["1000"]
from common import *
ev = importlib.import_module("02_evaluate"); W = ev.W; OUT = ev.OUT; o = {}
FF, N, R = ev.fold_objects("main", "logit", "encounter"); M = ev.meta("main"); p, y = M.pid.to_numpy(), M.y.to_numpy(); u, inv = np.unique(p, return_inverse=True)
MU = np.stack([np.bincount(np.random.default_rng([4, b]).integers(0, N, N), minlength=N) for b in range(1000)]).astype(np.int16)
# 2 flags, 4 cap_k (point values, mean over repeats; k-th crossing allowed while fewer than k earlier crossings)
acc = []; cap = {k: [] for k in (1, 2, 3)}
for F in FF:
    h = F.flags("all", .1); c = np.cumsum(h)-1; first = np.r_[0, np.cumsum(h)][F.st][F.i]; order = np.where(h, np.cumsum(h)-first, 0); g1, g2 = order == 1, order >= 2; f1 = F.flags("first", .1); new = f1 & ~h
    acc.append([F.rep, g1.sum(), (g1 & (F.y == 1)).sum(), g2.sum(), (g2 & (F.y == 1)).sum(), new.sum(), (new & (F.y == 1)).sum(), len(np.unique(F.i[g2 & (F.y == 1)])), len(np.setdiff1d(F.i[g2 & (F.y == 1)], F.i[g1 & (F.y == 1)]))])
    K = int(round(.1*len(F.s)))
    for k in cap:
        lo, hi = 0, len(F.s)-1; s = np.sort(F.s)[::-1]
        def pick(t): h = F.s >= t; cs = np.r_[0, np.cumsum(h)]; return h & (cs[1:]-cs[F.st][F.i] <= k)
        while lo < hi:
            m = (lo+hi)//2
            if pick(s[m]).sum() >= K: hi = m
            else: lo = m+1
        q = pick(s[lo]); cap[k].append([F.rep, len(np.unique(F.i[q & (F.y == 1)])), F.haspos.sum(), (q & (F.y == 1)).sum(), q.sum()])
a = np.array(acc)[:, 1:].sum(0)/R; o["flags"] = dict(first_flags=a[0], first_flags_ppv=a[1]/a[0], repeat_flags=a[2], repeat_flags_ppv=a[3]/a[2], new_flags_under_first=a[4], new_flags_ppv=a[5]/a[4], patients_found_only_on_a_repeat_flag=a[7])
o["cap_k"] = {str(k): dict(found=float(np.sum(np.array(v)[:, 1])/np.sum(np.array(v)[:, 2])), ppv=float(np.sum(np.array(v)[:, 3])/np.sum(np.array(v)[:, 4]))) for k, v in cap.items()}
# 3 prior-year inpatient count alone, ties broken by emergency then outpatient visits, then at random
d = load(W).set_index("encounter_id").loc[M.eid]; r = np.random.default_rng(8); base = d.number_inpatient.to_numpy()*1e4+d.number_emergency.to_numpy()*1e2+np.minimum(d.number_outpatient.to_numpy(), 99)
res = {"all": [], "first": []}; bt = {"all": np.zeros((1000, R, 12)), "first": np.zeros((1000, R, 12))}; me = {q: np.load(f"{W}/boot/main_logit_encounter_{q}_0.1_1000.npz") for q in res}; pt = {q: np.zeros((R, 12)) for q in res}
for rep in range(R):
    f = folds(p, rep); s = base+r.random(len(base))
    for k in range(5):
        i = np.flatnonzero(f == k); F = Fold(s[i], p[i], y[i]); F.pat = np.searchsorted(u, p[i][F.st]); F.str = M.stratum.to_numpy()[i][F.st]
        for q in res: pt[q][rep] += ev.counts(F, q, .1, np.ones(len(F.n), int)); bt[q][:, rep] += ev.counts_vec(F, q, .1, MU[:, F.pat])
for q in res: x, b = ev.ratios(pt[q])[:, 0], ev.ratios(bt[q]).mean(1)[:, 0]; o.setdefault("prior_use", {})[q] = dict(found=ev.summ(x, b), model_minus_prior_use=ev.summ(me[q]["pt"][:, 0]-x, me[q]["bt"][:, 0]-b))
json.dump(o, open(f"{OUT}/posthoc.json", "w"), indent=1, default=float); print(json.dumps(o, indent=1, default=float), flush=True)
# 1 refit
Mx, X = prepare(load(W)); k0 = ~np.isin(Mx.pid, dev_split(Mx.pid.to_numpy())); V = X[k0].to_numpy(float); assert (Mx.eid[k0].to_numpy() == M.eid.to_numpy()).all(); D = []
for b in range(R0):
    mu = MU[b]; f = folds(p, b % 10); c = np.zeros((4, 12))
    for k in range(5):
        tr, te = f != k, f == k
        for j, arm in enumerate(("encounter", "equal")):
            w = weights(arm, p[tr], y[tr])*mu[inv[tr]]; s = Logit().fit(V[tr], y[tr], w).predict(V[te]); F = Fold(s, p[te], y[te]); F.str = M.stratum.to_numpy()[te][F.st]; m = mu[np.searchsorted(u, p[te][F.st])].astype(int)
            for q, pol in enumerate(("all", "first")): c[2*q+j] += ev.counts(F, pol, .1, m)
    v = ev.ratios(c)[:, 0]; D.append([v[1]-v[0], v[2]-v[0], v[3]-v[2]])
D = np.array(D); pr = json.load(open(f"{OUT}/primary.json")); o["refit"] = dict(refits=R0, **{n: dict(mean=float(D[:, i].mean()), sd=float(D[:, i].std(ddof=1)), ci=[pr[n]["est"]-1.96*D[:, i].std(ddof=1), pr[n]["est"]+1.96*D[:, i].std(ddof=1)]) for i, n in enumerate(("primary", "policy", "equal_under_first"))})
json.dump(o, open(f"{OUT}/posthoc.json", "w"), indent=1, default=float); print(json.dumps(o["refit"], indent=1))
