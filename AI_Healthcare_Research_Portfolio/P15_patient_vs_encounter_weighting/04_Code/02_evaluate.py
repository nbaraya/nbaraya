"""Scores every configuration. Point values are means over repeats; intervals are percentile bootstraps of patients with the threshold recomputed in each draw.
Usage: 02_evaluate.py WORKDIR [draws]. Bootstrap parts are kept in WORKDIR/boot and skipped if present."""
import sys, json
from common import *
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LogisticRegression
W = sys.argv[1]; B = int(sys.argv[2]) if len(sys.argv) > 2 else 1000; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "05_Results"); os.makedirs(f"{W}/boot", exist_ok=True)
MAIN = [("logit", a) for a in ["encounter", "equal", "cap2", "one_random", "random_intercept", "first", "positive_once", "resample20"]]+[("boost", a) for a in ["encounter", "equal", "cap2", "one_random", "first", "positive_once"]]
EE = ["encounter", "equal"]
JOBS = [("main", l, a, p, .1) for l, a in MAIN for p in ("all", "first")]+[("main", "logit", a, "best", .1) for a in EE]+[("main", l, a, p, b) for l in ("logit", "boost") for a in EE for p in ("all", "first") for b in (.05, .2)]
JOBS += [("nohist", "logit", a, p, .1) for a in EE+["cap2", "one_random"] for p in ("all", "first")]+[("nohist", "boost", a, p, .1) for a in EE for p in ("all", "first")]+[("keepdeath", "logit", a, p, .1) for a in EE for p in ("all", "first")]
JOBS += [("shuffled", l, a, p, .1) for l in ("logit", "boost") for a in EE for p in ("all", "first")]+[("randorder", "logit", a, "first", .1) for a in EE]
META = {}; MULT = {}
def meta(c):
    if c not in META:
        M = pd.read_pickle(f"{W}/scores/{'main' if c == 'randorder' else c}_meta.pkl"); META[c] = M; M["stratum"] = np.select([(M.n >= a) & (M.n <= b) for a, b in STRATA], range(4))
    return META[c]
def fold_objects(c, l, a):
    M = meta(c); p, y = M.pid.to_numpy(), M.y.to_numpy(); S = np.load(f"{W}/scores/{'main' if c == 'randorder' else c}_{l}_{a}.npy"); u = np.unique(p); FF = []
    for rep in range(len(S)):
        f = folds(p, rep)
        for k in range(5):
            i = np.flatnonzero(f == k)
            if c == "randorder": i = i[np.lexsort((np.random.default_rng(700+5*rep+k).random(len(i)), p[i]))]     # same scores, encounter order within patients at random
            F = Fold(S[rep, i], p[i], y[i]); F.rows = i; F.pat = np.searchsorted(u, p[i][F.st]); F.str = M.stratum.to_numpy()[i][F.st]; F.rep = rep; FF.append(F)
    return FF, len(u), len(S)
def counts(F, pol, bud, m):
    """found by stratum, patients with a positive by stratum, encounters flagged true positive, positive encounters, distinct patients flagged, flags"""
    t = F.tau(pol, bud, m); mi = m[F.i]
    if pol == "all": hit = F.s >= t; fp = F.haspos & (F.maxpos >= t); found = np.bincount(F.str[fp], m[fp], 4)
    else: hit = (F.s >= t) & ((F.s == F.max[F.i]) if pol == "best" else (F.prev < t)); g = F.i[hit & (F.y == 1)]; found = np.bincount(F.str[g], m[g], 4)
    return np.r_[found, np.bincount(F.str[F.haspos], m[F.haspos], 4), mi[hit & (F.y == 1)].sum(), mi[F.y == 1].sum(), m[F.max >= t].sum(), mi[hit].sum()]
def above(v, q, st, Mu, t):
    """For each draw b: sum of multiplicities of items (value v, patient q, stratum st) with v >= t[b], by stratum."""
    out = np.zeros((len(t), 4))
    for g in range(4):
        k = np.flatnonzero((st == g) & (v >= t.min())); k = k[np.argsort(-v[k])]
        if len(k): C = np.cumsum(Mu[:, q[k]], 1, dtype=np.int32); j = np.searchsorted(-v[k], -t, side="right"); out[:, g] = np.where(j > 0, C[np.arange(len(t)), np.maximum(j-1, 0)], 0)
    return out
def counts_vec(F, pol, bud, Mu):
    """The same twelve counts for all bootstrap draws at once (Mu = draws x patients of this fold)."""
    a = np.arange(len(Mu)); enc = (Mu*F.n.astype(np.int32)).sum(1); K = np.round(bud*enc).astype(int); o, v, q = (F.oe, F.s, F.i) if pol == "all" else (F.op, F.max, np.arange(len(F.n))); o = o[:int(3.5*bud*len(F.s))] if pol == "all" else o[:min(len(o), int(3.5*bud*len(F.s)))]
    C = np.cumsum(Mu[:, q[o]], 1, dtype=np.int32); assert (C[:, -1] >= K).all(); t = v[o][(C < K[:, None]).sum(1)]
    pr = F.y == 1; hp = F.haspos; den = np.stack([Mu[:, hp & (F.str == g)].sum(1) for g in range(4)], 1); S = F.str[F.i]
    if pol == "all": found = above(F.maxpos[hp], np.flatnonzero(hp), F.str[hp], Mu, t); tp = above(F.s[pr], F.i[pr], S[pr], Mu, t).sum(1); fl = above(F.s, F.i, S, Mu, t).sum(1)
    else:
        if pol == "best": r = pr & (F.s == F.max[F.i]); found = above(F.s[r], F.i[r], S[r], Mu, t)
        else: found = above(F.s[pr], F.i[pr], S[pr], Mu, t)-above(np.minimum(F.s, F.prev)[pr], F.i[pr], S[pr], Mu, t)     # reaches the threshold here, minus those that had already reached it before
        tp = found.sum(1); fl = None
    dist = above(F.max, np.arange(len(F.n)), F.str, Mu, t).sum(1); return np.c_[found, den, tp, Mu[:, F.i[pr]].sum(1), dist, dist if fl is None else fl]
def ratios(c):   # c: (..., 12) summed over the folds of one repeat
    f, d = c[..., :4], c[..., 4:8]; return np.concatenate([(f.sum(-1)/d.sum(-1))[..., None], f/d, (c[..., 8]/c[..., 9])[..., None], (c[..., 8]/c[..., 11])[..., None], (c[..., 10]/c[..., 11])[..., None]], -1)
NAMES = ["found", "found_n1", "found_n2", "found_n3_4", "found_n5plus", "enc_sens", "ppv", "distinct_per_flag"]
def part(j):
    fn = f"{W}/boot/{'_'.join(map(str, j))}_{B}.npz"
    if not os.path.exists(fn):
        FF, N, R = fold_objects(*j[:3]); pt = np.zeros((R, 12)); bt = np.zeros((B, R, 12))
        if N not in MULT: MULT.clear(); MULT[N] = np.stack([np.bincount(np.random.default_rng([4, b]).integers(0, N, N), minlength=N) for b in range(B)]).astype(np.int16)
        for F in FF:
            pt[F.rep] += counts(F, j[3], j[4], np.ones(len(F.n), int)); Mu = MULT[N][:, F.pat]; v = counts_vec(F, j[3], j[4], Mu); bt[:, F.rep] += v
            if F.rep == 0: assert all((v[b] == counts(F, j[3], j[4], Mu[b].astype(int))).all() for b in (0, 1)), "fast and plain counts differ"
        np.savez(fn, pt=ratios(pt), bt=ratios(bt).mean(1), cnt=pt.mean(0)); print(j, flush=True)
    z = np.load(fn); return z["pt"], z["bt"], z["cnt"]
def summ(pt, bt): return dict(est=float(pt.mean()), ci=[float(x) for x in np.percentile(bt, [2.5, 97.5])], rep_sd=float(pt.std(ddof=1)), rep_range=[float(pt.min()), float(pt.max())])
def key(j): return f"{j[0]}|{j[1]}|{j[2]}|{j[3]}|{int(round(100*j[4]))}"
def main():
    Z = {}; rows = []
    for j in JOBS:
        if os.path.exists(f"{W}/scores/{'main' if j[0] == 'randorder' else j[0]}_{j[1]}_{j[2]}.npy"): Z[j] = part(j)
    for j, (pt, bt, cnt) in Z.items():
        ref = Z[j[:2]+("encounter",)+j[3:]]; allp = Z.get((("main",) if j[0] == "randorder" else j[:1])+j[1:3]+("all", j[4]))
        for q, nm in enumerate(NAMES):
            r = dict(config=j[0], learner=j[1], arm=j[2], policy=j[3], budget=int(round(100*j[4])), metric=nm); s = summ(pt[:, q], bt[:, q]); r.update(est=s["est"], lo=s["ci"][0], hi=s["ci"][1], rep_sd=s["rep_sd"])
            d = summ(pt[:, q]-ref[0][:, q], bt[:, q]-ref[1][:, q]); r.update(diff_enc=d["est"], diff_enc_lo=d["ci"][0], diff_enc_hi=d["ci"][1], diff_enc_rep_sd=d["rep_sd"], diff_enc_rep_min=d["rep_range"][0], diff_enc_rep_max=d["rep_range"][1])
            if allp is not None: e = summ(pt[:, q]-allp[0][:, q], bt[:, q]-allp[1][:, q]); r.update(diff_all=e["est"], diff_all_lo=e["ci"][0], diff_all_hi=e["ci"][1])
            if nm == "found": r.update(found_n=cnt[:4].sum(), patients_pos=cnt[4:8].sum(), flags=cnt[11], distinct=cnt[10], tp_enc=cnt[8])
            rows.append(r)
    pd.DataFrame(rows).to_csv(f"{OUT}/yield.csv", index=False)
    g = lambda a, p, l="logit", c="main": Z[(c, l, a, p, .1)]; k = lambda x, y: dict(**summ(x[0][:, 0]-y[0][:, 0], x[1][:, 0]-y[1][:, 0]))
    o = dict(margin=.01, draws=B, primary=k(g("equal", "all"), g("encounter", "all")), policy=k(g("encounter", "first"), g("encounter", "all")), equal_under_first=k(g("equal", "first"), g("encounter", "first")), both=k(g("equal", "first"), g("encounter", "all")),
      boost=dict(primary=k(g("equal", "all", "boost"), g("encounter", "all", "boost")), policy=k(g("encounter", "first", "boost"), g("encounter", "all", "boost")), equal_under_first=k(g("equal", "first", "boost"), g("encounter", "first", "boost"))))
    x = o["primary"]; o["verdict"] = "equivalent within margin" if x["ci"][0] > -.01 and x["ci"][1] < .01 else "not equivalent"; json.dump(o, open(f"{OUT}/primary.json", "w"), indent=1); print(json.dumps(o, indent=1))
    # discrimination and calibration under two units of evaluation; flag concentration
    D = []
    for c, L in (("main", MAIN), ("nohist", [("logit", a) for a in EE]+[("boost", a) for a in EE])):
        M = meta(c); p, y, n, st = M.pid.to_numpy(), M.y.to_numpy(), M.n.to_numpy(), M.stratum.to_numpy(); w = 1/n
        for l, a in L:
            S = np.load(f"{W}/scores/{c}_{l}_{a}.npy"); acc = []
            for rep, s in enumerate(S):
                f = folds(p, rep); r = {}; lo = np.log(s/(1-s))[:, None]
                for nm, ww in (("enc", np.ones(len(y))), ("pat", w)):
                    r["auc_"+nm] = np.mean([roc_auc_score(y[f == k], s[f == k], sample_weight=ww[f == k]) for k in range(5)]); r["oe_"+nm] = (ww*y).sum()/(ww*s).sum(); r["slope_"+nm] = LogisticRegression(C=1e9).fit(lo, y, sample_weight=ww).coef_[0, 0]
                for q, (e, h) in enumerate(["1", "2", "3_4", "5plus"][q_:q_+1]+[None] for q_ in range(4)): r["oe_n"+e] = y[st == q].sum()/s[st == q].sum()
                fl = np.zeros(len(y), bool)
                for k in range(5): i = np.flatnonzero(f == k); fl[i] = Fold(s[i], p[i], y[i]).flags("all", .1)
                per = np.bincount(np.unique(p, return_inverse=True)[1], fl); r.update(share_n3plus=fl[n >= 3].sum()/fl.sum(), share_repeat=1-(per > 0).sum()/fl.sum(), share_top1pct=np.sort(per)[::-1][:int(round(.01*len(per)))].sum()/fl.sum(), patients_3plus_flags=(per >= 3).sum(), max_flags=per.max(), flagged_share_all_patients=(per > 0).mean()); acc.append(r)
            D.append(dict(config=c, learner=l, arm=a, **pd.DataFrame(acc).mean().to_dict(), auc_enc_sd=pd.DataFrame(acc).auc_enc.std()))
    pd.DataFrame(D).to_csv(f"{OUT}/models.csv", index=False)
    json.dump(dict(share_encounters_n3plus=float((meta("main").n >= 3).mean()), random_found_all=float(np.mean([1-(1-.1)**q for q in meta("main").groupby("pid").y.sum().loc[lambda v: v > 0]]))), open(f"{OUT}/reference.json", "w"), indent=1)
if __name__ == "__main__": main()
