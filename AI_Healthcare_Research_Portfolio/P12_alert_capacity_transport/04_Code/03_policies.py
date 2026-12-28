"""Tune alert policies, move them between hospitals, and score them on the target test split. Usage: 03_policies.py WORKDIR
Writes transfer.json, factorial.csv, local_n.csv, budgets.csv, sensitivity.csv, seeds.csv."""
import sys, os, json
from common import *
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); R = f"{HERE}/../05_Results"; NB = 2000; HAS = {}
def data(h, col, k=0, split=2, unknown=False):
    s = pd.read_parquet(f"{W}/scores_{h}_{k}.parquet"); P = pd.read_parquet(f"{W}/pat_{h}_{k}.parquet"); P = P[P.split == split].copy()
    if unknown: P.loc[P.onset_unknown, "onset"] = 6
    m = np.isin(s.pid, P.pid); return Pats(s[col].to_numpy()[m], s.pid.to_numpy()[m], s.t.to_numpy()[m], P)
def tune_rules(C, I, D, B, idx=None):
    """Budget threshold index per rule, and budget-adjusted timely detection for every rule and threshold in the (sub)sample."""
    idx = np.arange(len(D.hours)) if idx is None else idx; w, raw, adj = score(C[:, :, idx], I[:, :, idx], D.hours[idx], D.elig[idx], B)
    ok = w <= B; j = np.where(ok.any(1), ok.argmax(1), w.shape[1]-1); return j, w, adj
def pick(v, src=None):
    b = np.flatnonzero(v >= v.max()-1e-12); return int(src) if src in b else int(b[0])
def arms(rs, js, jl, adjl):
    """(rule, threshold index) of the four transfer arms given source rule/threshold and local tuning results."""
    n = len(RULES); r3 = pick(adjl[:, js], rs); r4 = pick(adjl[np.arange(n), jl], rs); return dict(unchanged=(rs, js), threshold=(rs, int(jl[rs])), rule=(r3, js), both=(r4, int(jl[r4])))
def boot_idx(D, seed=7): return np.random.default_rng(seed).integers(0, len(D.S), (NB, len(D.S)))
def evaluate(C, I, D, a, B, bi=None):
    c, i = C[a[0], a[1]].astype(int), I[a[0], a[1]].astype(int); w, raw, adj = score(c, i, D.hours, D.elig, B); n = int(((i > 0) & D.elig).sum())
    o = dict(rule=RULES[a[0]], tau_index=a[1], workload=float(w), raw=float(raw), adjusted=float(adj), over_budget=bool(w > 1.1*B), alerts_per_timely=float(c.sum()/max(n, 1)), timely_n=n, eligible=int(D.elig.sum()), patients_alerted=float((c > 0).mean()))
    if bi is not None:
        bw, br, ba = score(c[bi], i[bi], D.hours[bi], D.elig[bi], B); o["_b"] = (bw, br, ba)
        for n_, v in (("workload", bw), ("raw", br), ("adjusted", ba)): o[n_+"_ci"] = np.quantile(v, [.025, .975]).tolist()
    return o
def diff(a, b): return {m: dict(est=a[m]-b[m], ci=np.quantile(a["_b"][q]-b["_b"][q], [.025, .975]).tolist()) for q, m in enumerate(("workload", "raw", "adjusted"))}
def clean(o): return {k: v for k, v in o.items() if k != "_b"}
def setup(s, h, kind, k=0, window=WINDOW, unknown=False):
    col = f"{s}_{kind}"; Ds, Dl, Dt = data(s, col, k, 1, unknown), data(h, col, k, 1, unknown), data(h, col, k, 2, unknown); T = grid_for(Ds, Dl)
    return Ds, Dl, Dt, T, table(Ds, T, window), table(Dl, T, window), table(Dt, T, window)
def transfer(U, B, bi=None, source_rule=None):
    Ds, Dl, Dt, T, ts, tl, tt = U; js, ws, adjs = tune_rules(ts[0], ts[1], Ds, B); rs = pick(adjs[np.arange(len(RULES)), js]) if source_rule is None else source_rule; jl, wl, adjl = tune_rules(tl[0], tl[1], Dl, B)
    A = arms(rs, int(js[rs]), jl, adjl); return A, {n: evaluate(tt[0], tt[1], Dt, a, B, bi) for n, a in A.items()}, dict(source_rule=RULES[rs], source_tau=float(T[js[rs]]), source_val={RULES[r]: float(adjs[r, js[r]]) for r in range(len(RULES))}, local_val={RULES[r]: float(adjl[r, jl[r]]) for r in range(len(RULES))}, js=js, jl=jl, adjl=adjl, rs=rs)
if __name__ == "__main__":
    res = {}; fac = []; loc = []; bud = []; sens = []; seeds = []
    for s, h in ("AB", "BA"):
        d = f"{s}to{h}"; U = setup(s, h, "lgb"); Ds, Dl, Dt, T, ts, tl, tt = U; bi = boot_idx(Dt); A, E, inf = transfer(U, 20, bi)
        r = dict(arms={n: clean(e) for n, e in E.items()}, primary=diff(E["unchanged"], E["both"]), threshold_vs_both=diff(E["threshold"], E["both"]), rule_vs_both=diff(E["rule"], E["both"]), unchanged_vs_threshold=diff(E["unchanged"], E["threshold"]),
                 info={k: v for k, v in inf.items() if k not in ("js", "jl", "adjl", "rs")}, taus={n: float(T[a[1]]) for n, a in A.items()})
        # the same policy at home, on the source test split
        Dh = data(s, f"{s}_lgb"); th = table(Dh, T); r["home"] = clean(evaluate(th[0], th[1], Dh, A["unchanged"], 20, boot_idx(Dh)))
        # model trained and tuned in the target hospital
        V = setup(h, h, "lgb"); _, Ev, _ = transfer(V, 20, bi); r["local_model"] = clean(Ev["both"]); r["local_model_vs_both"] = diff(Ev["both"], E["both"])
        res[d] = r; print(d, json.dumps(r, indent=1), flush=True)
        for q, rule in enumerate(RULES):
            _, e, i = transfer(U, 20, bi, q)
            for n, v in e.items(): dd = diff(v, e["both"]); fac.append(dict(direction=d, source_rule=rule, arm=n, rule=v["rule"], workload=v["workload"], raw=v["raw"], adjusted=v["adjusted"], lo=v["adjusted_ci"][0], hi=v["adjusted_ci"][1], diff_both=dd["adjusted"]["est"], diff_lo=dd["adjusted"]["ci"][0], diff_hi=dd["adjusted"]["ci"][1], alerts_per_timely=v["alerts_per_timely"]))
        rng = np.random.default_rng(11); full = {n: E[n]["adjusted"] for n in E}
        for n in (50, 100, 250, 500, 1000, 2000):
            acc = {a: [] for a in A}
            for _ in range(200):
                ix = rng.choice(len(Dl.S), n, replace=False); jl, wl, adjl = tune_rules(tl[0], tl[1], Dl, 20, ix)
                for a, z in arms(inf["rs"], int(inf["js"][inf["rs"]]), jl, adjl).items(): e = evaluate(tt[0], tt[1], Dt, z, 20); acc[a].append((e["workload"], e["raw"], e["adjusted"], e["rule"] != RULES[inf["rs"]], e["over_budget"]))
            for a, v in acc.items(): v = np.array(v, float); loc.append(dict(direction=d, n=n, arm=a, adjusted=v[:, 2].mean(), adj_lo=np.quantile(v[:, 2], .025), adj_hi=np.quantile(v[:, 2], .975), workload=v[:, 0].mean(), w_lo=np.quantile(v[:, 0], .025), w_hi=np.quantile(v[:, 0], .975), raw=v[:, 1].mean(), over=v[:, 4].mean(), rule_changed=v[:, 3].mean(), below_unchanged=float((v[:, 2] < full["unchanged"]-1e-12).mean())))
        def add(name, U_, B, store):
            _, e, i = transfer(U_, B, boot_idx(U_[2])); x = diff(e["unchanged"], e["both"]); y = diff(e["threshold"], e["both"])
            for n, v in e.items(): store.append(dict(direction=d, analysis=name, budget=B, arm=n, rule=v["rule"], source_rule=i["source_rule"], workload=v["workload"], raw=v["raw"], adjusted=v["adjusted"], lo=v["adjusted_ci"][0], hi=v["adjusted_ci"][1], diff=x["adjusted"]["est"], diff_lo=x["adjusted"]["ci"][0], diff_hi=x["adjusted"]["ci"][1], thr_diff=y["adjusted"]["est"], alerts_per_timely=v["alerts_per_timely"], eligible=v["eligible"]))
            print(d, name, B, {n: (v["rule"], round(v["workload"], 1), round(v["adjusted"], 3)) for n, v in e.items()}, flush=True)
        for B in (10, 20, 40): add("main", U, B, bud)
        add("logit", setup(s, h, "logit"), 20, sens); add("notiming", setup(s, h, "notiming"), 20, sens)
        for nm, w in (("window6", (-6, 0)), ("window12to3", (-12, 3)), ("any_before", (-10**5, 0))): add(nm, setup(s, h, "lgb", window=w), 20, sens)
        add("onset_unknown_row6", setup(s, h, "lgb", unknown=True), 20, sens)
        # strict: first alert of the whole stay inside the window (same policies as the main analysis)
        res[d]["strict_first"] = {}
        for n, a in A.items():
            f = tt[2][a[0], a[1]]; res[d]["strict_first"][n] = dict(in_window=float(((f >= 0) & (f >= Dt.onset-12) & (f <= Dt.onset))[Dt.elig].mean()), earlier=float(((f >= 0) & (f < Dt.onset-12))[Dt.elig].mean()), none_by_onset=float(((f < 0) | (f > Dt.onset))[Dt.elig].mean()))
        for k in range(1, 6):
            _, e, i = transfer(setup(s, h, "lgb", k), 20)
            for n, v in e.items(): seeds.append(dict(direction=d, seed=k, arm=n, rule=v["rule"], source_rule=i["source_rule"], workload=v["workload"], raw=v["raw"], adjusted=v["adjusted"], diff=e["unchanged"]["adjusted"]-e["both"]["adjusted"]))
    S = pd.DataFrame(seeds); res["seeds"] = {d: dict(diff_min=float(g["diff"].min()), diff_max=float(g["diff"].max()), diff_mean=float(g["diff"].mean()), work_min=float(g[g.arm == "unchanged"].workload.min()), work_max=float(g[g.arm == "unchanged"].workload.max())) for d, g in S.groupby("direction")}
    json.dump(res, open(f"{R}/transfer.json", "w"), indent=1)
    for n, x in (("factorial", fac), ("local_n", loc), ("budgets", bud), ("sensitivity", sens), ("seeds", seeds)): pd.DataFrame(x).to_csv(f"{R}/{n}.csv", index=False)
