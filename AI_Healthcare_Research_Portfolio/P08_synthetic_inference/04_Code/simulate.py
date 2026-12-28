"""simulate.py pop.npz outdir generator n R M RM B RB master_seed
Independent unit: one simulated real sample (replicate). Real samples are identical across generators."""
import sys, os, time
import numpy as np
from generators import GENERATORS, CELLS, D
import contrasts as C
RATIOS = np.array([1, 5, 10, 100, 1000])

def draw(rng, p, m): return rng.multinomial(m, p / p.sum())

def replicate(pmf, gen, n, M, B, seed, rep):
    r0 = np.random.default_rng([seed, n, rep])
    rg = np.random.default_rng([seed, n, rep, 1 + list(GENERATORS).index(gen)])
    f = GENERATORS[gen]
    cells = r0.choice(D, n, p=pmf); X = CELLS[cells].astype(np.int64)
    o = {}
    e, v = C.rd(np.bincount(cells, minlength=D)); o["real_e"], o["real_v"] = e[0], v[0]
    e, v = C.rd(np.stack([r0.multinomial(m, pmf) for m in RATIOS * n])); o["ind_e"], o["ind_v"] = e, v
    p = f(X, rg); o["gen_e"] = C.rd(p)[0][0]
    e, v = C.rd(np.stack([draw(rg, p, m) for m in RATIOS * n])); o["syn_e"], o["syn_v"] = e, v
    if M:   # M proper syntheses: each generator refitted to its own bootstrap resample of the real records
        q = [f(X[rg.integers(n, size=n)], rg) for _ in range(M)]
        es, vs = zip(*[C.rd(np.stack([draw(rg, a, m) for a in q])) for m in RATIOS * n])
        es, vs = np.array(es), np.array(vs)
        o["mi_q"], o["mi_u"], o["mi_b"] = es.mean(1), vs.mean(1), es.var(1, ddof=1)
    if B:   # whole-pipeline bootstrap: resample source, refit generator, re-evaluate the generator-implied contrast
        bs = np.concatenate([C.rd(np.stack([f(X[rg.integers(n, size=n)], rg) for _ in range(b)]))[0] for b in [25] * (B // 25)])
        o["boot_var"], o["boot_mean"] = np.nanvar(bs, 0, ddof=1), np.nanmean(bs, 0)
    return o

if __name__ == "__main__":
    pop, out, gen = sys.argv[1:4]; n, R, M, RM, B, RB, seed = map(int, sys.argv[4:11])
    pmf = np.load(pop)["pmf"]; t0 = time.process_time(); acc = {}
    for rep in range(R):
        for k, v in replicate(pmf, gen, n, M if rep < RM else 0, B if rep < RB else 0, seed, rep).items():
            acc.setdefault(k, []).append(v)
    os.makedirs(out, exist_ok=True)
    np.savez_compressed(f"{out}/{gen}_{n}.npz", truth=C.rd(pmf)[0][0], cpu=time.process_time() - t0, **{k: np.array(v) for k, v in acc.items()})
    print(gen, n, R, "cpu s", round(time.process_time() - t0), flush=True)
