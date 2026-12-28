"""All analyses. Usage: run.py RAWDIR PART...   Parts are listed in run_all.sh; each writes its own file to 05_Results."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
RAW = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../05_Results"); SEED = 20261228
MAIN = ("H", "J"); PAIRS = dict(primary=MAIN, early=("H", "I"), late=("I", "J"), assay=("D", "E"))
EARLY = ["a1c"] + [c for c in ORDER if c != "a1c"]
CELLS = {f"{g}_{w}_{s}": (g, s == "sep", w) for g, ws in dict(cart=("res", "fit", "ign", "col"), arf=("res",), copula=("res",)).items() for w in ws for s in ("sep", "cond")}
CELLS |= {"cartout_res_cond": (lambda: Cart(force=("a1c",)), False, "res"), "leaf20_res_cond": (lambda: Cart(leaf=20), False, "res"), "leaf50_res_cond": (lambda: Cart(leaf=50), False, "res"),
          "leaf20_res_sep": (lambda: Cart(leaf=20), True, "res"), "leaf50_res_sep": (lambda: Cart(leaf=50), True, "res"), "early_res_cond": (lambda: Cart(order=EARLY), False, "res"), "early_res_sep": (lambda: Cart(order=EARLY), True, "res")}
def save(name, rows, cols):
    pd.DataFrame(rows, columns=cols).to_csv(f"{OUT}/{name}.csv.gz", index=False, float_format="%.6g", compression=dict(method="gzip", mtime=0))
def rng_for(*k):
    """Used by parts real and boot only. It keeps only bytes 5-8 of each key, so different cells can share a stream (harmless there: replicates
    are successive draws from one stream) but replicate numbers would not be distinguished. See the protocol addendum."""
    return np.random.default_rng([SEED] + [int.from_bytes(str(x).encode()[:8].ljust(8, b"_"), "big") % 2**32 for x in k])
def rng_rep(*k):
    import hashlib; return np.random.default_rng(int.from_bytes(hashlib.sha256(repr((SEED,) + tuple(map(str, k))).encode()).digest()[:16], "big"))
def srs(d, rng):
    i = np.concatenate([rng.choice(np.where(d.t == k)[0], (d.t == k).sum(), p=d.w[d.t == k] / d.w[d.t == k].sum()) for k in (0, 1)]); return d.iloc[i].assign(w=1.)
def head(S, n, mult):      # the first single-size release inside a larger one (synthetic files list period 0 first)
    return S.iloc[np.r_[np.arange(n[0]), mult * n[0] + np.arange(n[1])]]

def part_flow():
    o = {}
    for c in "DEHIJ":
        x = cycle(c, RAW); k = x[x.ok]; o[c] = dict(examined=len(x), complete=len(k), a1c_missing=int(x.a1c.isna().sum()), strata=int(k.strat.nunique()), psus=int(k.groupby("strat").psu.nunique().sum()),
            weighted=dict(zip(STATS, stats(k.a1c, k.age, k.w))), unweighted=dict(zip(STATS, stats(k.a1c, k.age, np.ones(len(k))))),
            allA1c=dict(zip(STATS, stats(*[x[x.a1c.notna() & (x.w > 0)][q] for q in ("a1c", "age", "w")]))), desc={v: float(np.average(k[v], weights=k.w)) for v in ("age", "female", "bmi", "smoker", "dxdm", "sbp", "chol", "a1c")},
            race={int(r): float(k.w[k.race == r].sum() / k.w.sum()) for r in range(1, 6)}, race_unweighted={int(r): float((k.race == r).mean()) for r in range(1, 6)}, college=float(np.average(k.edu >= 4, weights=k.w)))
    json.dump(o, open(f"{OUT}/flow.json", "w"), indent=1)

def part_real(name, R=500):
    d = pair(*PAIRS[name], RAW); r = rng_for("real", name); rows = [["real", 0, *contrast(d)], ["real_unw", 0, *contrast(d, np.ones(len(d)))]]
    rows += [["design", b, *contrast(d, w)] for b, w in enumerate(raowu(d, r, 1000))] + [["ideal", b, *contrast(srs(d, r))] for b in range(R)]
    for c in (list(CELLS) if name == "primary" else ["cart_res_sep", "cart_res_cond", "cart_ign_sep", "cart_ign_cond"]):
        q = rng_for("real", name, c[:8], c[8:]); K = R if c.startswith("cart_res") else 200; t0 = time.time()
        rows += [[c, b, *contrast(synth(d, d.w, *CELLS[c], q))] for b in range(K)]; print(name, c, round(time.time() - t0), flush=True)
    save(f"real_{name}", rows, ["what", "rep"] + STATS)

def part_boot(B=200):
    d = pair(*MAIN, RAW); r = rng_for("boot"); rows = []
    for b, w in enumerate(raowu(d, r, B)):
        k = w > 0; e = d[k].reset_index(drop=True); rows.append(["real", b, *contrast(e, w[k])])
        for c in ("cart_res_sep", "cart_res_cond"): rows.append([c, b, *contrast(synth(e, w[k], *CELLS[c], r, mult=5))])
    save("boot", rows, ["what", "rep"] + STATS)

def part_known(cell, K=100, deltas=(0, .1, .2, .4)):
    d = pair(*MAIN, RAW); base = tail_shift(d, 1.); rows = []
    for b in range(K):
        r = rng_rep("known", b); e = relabel(d, r); X = [inject(e, base, D, r) for D in deltas]; q = rng_rep("known", b, cell); n = [int((e.t == k).sum()) for k in (0, 1)]
        for D, x in zip(deltas, X):
            S = synth(x, x.w, *CELLS[cell], q, mult=5)
            rows += [["real", D, b, *contrast(x)], ["large", D, b, *contrast(S)], ["release", D, b, *contrast(head(S, n, 5))]]
    assert pd.DataFrame(rows)[lambda z: z[0] == "real"][5].nunique() > K / 2      # replicates must differ
    save(f"known_{cell}", rows, ["what", "delta", "rep"] + STATS)

def part_truth():
    d = pair(*MAIN, RAW); base = tail_shift(d, 1.); v = stdw(d.age.values, d.w.values)
    json.dump(dict(p50=float(quant(d.a1c, v, .5)[0]), p90=float(quant(d.a1c, v, .9)[0]), truth={str(D): dict(zip(STATS, truth(d, base, D))) for D in (0, .1, .2, .4)}), open(f"{OUT}/truth.json", "w"), indent=1)

def part_posthoc(R=200):
    """Post hoc: what the excess error is made of. ideal2 = a random draw from a random draw (no model); x10 = ten times more synthetic records."""
    d = pair(*MAIN, RAW); r = rng_rep("posthoc"); rows = []
    for b in range(R):
        e = srs(d, r); rows.append(["ideal2", b, *contrast(srs(e, r))])
        for c in ("cart_res_sep", "cart_res_cond", "cart_fit_sep", "cart_fit_cond"): rows.append([c + "_x10", b, *contrast(synth(d, d.w, *CELLS[c], r, mult=10))])
    save("posthoc", rows, ["what", "rep"] + STATS)

def part_carried(R=200):
    """Post hoc: how much of the real change the other recorded variables carry. Cycle is withheld from the HbA1c model only."""
    rows = []
    for name in ("primary", "assay"):
        d = pair(*PAIRS[name], RAW); r = rng_rep("carried", name)
        rows += [[name, b, *contrast(synth(d, d.w, lambda: Cart(blind=("a1c",)), False, "res", r, mult=5))] for b in range(R)]
    save("carried", rows, ["what", "rep"] + STATS)

def part_diag(K=50, D=.2):
    """Do ordinary fidelity measures notice a lost trend? Real reference: an independent weighted draw from the same file."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import cross_val_predict
    from sklearn.metrics import roc_auc_score
    from scipy.stats import ks_2samp
    d = pair(*MAIN, RAW); base = tail_shift(d, 1.); rows = []; C = ["t"] + ORDER
    for b in range(K):
        r = rng_rep("known", b); e = relabel(d, r); x = [inject(e, base, v, r) for v in (0, .1, .2, .4)][2]; ref = srs(x, r)[C].astype(float); q = rng_rep("diag", b); th = contrast(x)[2]
        for c in ("ideal", "cart_res_sep", "cart_res_cond", "copula_res_sep", "copula_res_cond", "arf_res_sep", "arf_res_cond"):
            S = srs(x, q) if c == "ideal" else synth(x, x.w, *CELLS[c], q); th_s = contrast(S)[2]; S = S[C].astype(float)
            ks = [ks_2samp(ref[v], S[v]).statistic for v in ORDER]; cor = np.abs(np.corrcoef(ref.T) - np.corrcoef(S.T))[np.triu_indices(len(C), 1)]
            kt = max(ks_2samp(ref.a1c[ref.t == k], S.a1c[S.t == k]).statistic for k in (0, 1)); Z = np.r_[ref.values, S.values]; y = np.r_[np.zeros(len(ref)), np.ones(len(S))]
            auc = roc_auc_score(y, cross_val_predict(RandomForestClassifier(50, min_samples_leaf=20, random_state=b), Z, y, cv=3, method="predict_proba")[:, 1])
            rows.append([c, b, np.mean(ks), max(ks), ks[-1], cor.mean(), abs(np.corrcoef(ref.T)[0, -1] - np.corrcoef(S.T)[0, -1]), kt, auc, th, th_s])
    save("diag", rows, ["what", "rep", "ks_mean", "ks_max", "ks_a1c", "corr_mean", "corr_cycle_a1c", "ks_a1c_within", "auc", "real", "syn"])

def part_deep(kind, sep, K):
    d = pair(*MAIN, RAW); rows = []; f = f"deep_{kind}_{sep}"
    for b in range(K):
        t0 = time.time(); rows.append([f"{kind}_res_{sep}", b, *contrast(synth(d, d.w, kind.lower(), sep == "sep", "res", rng_rep("deep", kind, sep, b)))]); save(f, rows, ["what", "rep"] + STATS); print(f, b, round(time.time() - t0), flush=True)

if __name__ == "__main__":
    for a in sys.argv[2:]:
        t0 = time.time(); p, *k = a.split(":"); globals()["part_" + p](*[int(x) if x.isdigit() else x for x in k]); print(a, round(time.time() - t0), "s", flush=True)
