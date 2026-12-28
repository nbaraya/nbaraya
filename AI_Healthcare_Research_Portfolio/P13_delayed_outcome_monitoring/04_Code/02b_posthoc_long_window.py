"""POST HOC (protocol deviation 1). Same streams (same seeds) as part A, maturity window lengthened to 75 days.
usage: 02b_posthoc_long_window.py TMP -> 05_Results/posthoc_long_window.json"""
import sys,os,json,zlib,importlib.util,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import simlib as S
sp=importlib.util.spec_from_file_location("sim2",f"{H}/02_simulate.py"); A=importlib.util.module_from_spec(sp)
TMP=sys.argv[1]; sys.argv=[sys.argv[0],TMP,"-"]; sp.loader.exec_module(A)
pool=np.load(f"{TMP}/pool_diabetes_0.npz"); LM=75; out={}; same=[]
def run(s,rep,n):
    name=f"diabetes-0-30-event_first-{s}-{rep}"; f=f"{TMP}/sim/LONG-{s}-{rep}.tmp.npy"
    if os.path.exists(f): return np.load(f)
    x=S.simulate(pool,n,30,zlib.crc32(name.encode()),misspec=False,M=LM,**A.SC[s])
    y=np.load(f"{TMP}/sim/{name}.npy"); same.append(bool(np.allclose(x[:,[0,1,3,6,7,9]],y[:,[0,1,3,6,7,9]])))   # identical streams
    np.save(f,x[:,[2,8]]); return x[:,[2,8]]
c=run("none","cal",4000)[:,:,-1]; h=np.quantile(c,.9,axis=0); rng=np.random.default_rng(5)
hb=np.stack([np.quantile(c[rng.integers(0,len(c),len(c))],.9,axis=0) for _ in range(1000)]); out["limits"]=h.tolist()
for s,rep in [("none","chk")]+[(s,"alt") for s in("step15","slower","faster","asc_up","asc_down","vol_up","vol_down","step15+slower")]:
    x=run(s,rep,2000); d=np.minimum((x<=h[None,:,None]).sum(2)+1,365); a=x[:,:,-1]>h; rb=[];pb=[]
    for b in range(1000):
        j=rng.integers(0,len(x),len(x)); w=np.bincount(j,minlength=len(x)); k=(x<=hb[b][None,:,None]).sum(2); rb.append(w@np.minimum(k+1,365)/len(x)); pb.append(w@(k<365)/len(x))
    q=lambda v,i:[float(z) for z in np.quantile(np.array(v)[:,i],[.025,.975])]
    out[s]={m:dict(rmdt=float(d[:,i].mean()),rmdt_ci=q(rb,i),p365=float(a[:,i].mean()),p365_ci=q(pb,i)) for i,m in enumerate(("maturity75_cusum","maturity75_oe"))}; print(s,out[s],flush=True)
out["streams_identical_to_part_A"]=all(same) if same else None
json.dump(out,open(f"{H}/../05_Results/posthoc_long_window.json","w"),indent=1)
