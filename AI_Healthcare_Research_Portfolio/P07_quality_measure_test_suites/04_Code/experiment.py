"""Kill matrices. Usage: experiment.py SYNTHEA.pkl OUTDIR systematic|heldout [nproc]"""
import sys, pickle, numpy as np
from multiprocessing import Pool
from measures import MEASURES as REF
import mutate, suites
CODE = {"NOT_ELIGIBLE":0,"EXCLUDED":1,"NOT_MET":2,"MET":3}
MS = list(REF)
def enc(o):       # encode any output as an integer; -1 = exception / invalid
    if isinstance(o, tuple): return o[0]*1000+o[1]
    return CODE.get(o, -1)
def run(f, pool):
    r = np.empty(len(pool), dtype=np.int32)
    for i, p in enumerate(pool):
        try: r[i] = enc(f(p))
        except Exception: r[i] = -1
    return r
def init(path):
    global POOLS
    syn = pickle.load(open(path,"rb"))
    POOLS = {m: {"synthea": syn, "boundary": suites.boundary_suite(m), "witness": suites.witness_pool(20000, 7000+i)} for i, m in enumerate(MS)}
def job(a):
    kind, k, x = a
    try: f = (mutate.build(x["source"]) if kind=="systematic" else __import__("heldout_faults").build(x))[x["measure"]]
    except Exception as e: return k, None
    return k, {n: run(f, q) for n, q in POOLS[x["measure"]].items()}
if __name__ == "__main__":
    path, out, kind = sys.argv[1:4]; nproc = int(sys.argv[4]) if len(sys.argv)>4 else 3
    items = list(mutate.mutants()) if kind=="systematic" else __import__("heldout_faults").FAULTS
    init(path); ref = {m: {n: run(REF[m], q) for n, q in POOLS[m].items()} for m in MS}
    with Pool(nproc) as p:   # forked workers share the pools read-only
        R = dict(p.imap_unordered(job, [(kind,k,x) for k,x in enumerate(items)], chunksize=4))
    meta = [{a:b for a,b in x.items() if a!="source"} for x in items]
    pickle.dump(dict(meta=meta, ref=ref, out=[R[k] for k in range(len(items))]), open(f"{out}/{kind}.pkl","wb")); print(kind, len(items), "failed to load:", sum(R[k] is None for k in R))
