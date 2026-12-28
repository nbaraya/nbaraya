"""Gaps that really occurred in test participants. Usage: 05_natural.py WORK mode RESULTS
Eligible: 12.5 to 185 minutes between two readings (2 to 36 missing), 2 h of unbroken readings before and 3 h after. The outage itself has no truth,
so there is no complete-data reference; errors after reconnection are measured against later readings."""
import sys,json,pickle,hashlib,numpy as np,pandas as pd
from outage import *
W,mode,O=sys.argv[1:4]; a=pd.read_pickle(f"{W}/tidy.pkl"); tr=a[a.split=="train"]
te=a[a.split=="test"] if mode=="test" else tr[tr.pid.map(lambda p:int(hashlib.sha256(("dev"+p).encode()).hexdigest(),16)%2)==1]
gp=json.load(open(f"{W}/{mode}/gp.json")); out={}; G=[]
for p,x in te.groupby("pid",sort=False):
    s=[(y.t.values,y.g.values) for _,y in x.groupby("seg",sort=False)]
    for (t0,g0),(t1,g1) in zip(s,s[1:]):
        dt=t1[0]-t0[-1]; n=int(round(dt/5))-1
        if 12.5<=dt<=185 and len(g0)>=PRE and len(g1)>=POST+HMAX: G.append((p,n,abs(g0[-1]-g0[-4])/15,np.r_[g0[-PRE:],np.full(n,np.nan),g1[:POST+HMAX]]))
out["gaps_total_12.5_185"]=int(((te.dt>=12.5)&(te.dt<=185)).sum())
rng=np.random.default_rng(3)
for kind in("ridge","gb"):
    M=pickle.load(open(f"{W}/{mode}/model_12_{kind}.pkl","rb")); full=pickle.load(open(f"{W}/{mode}/part_12_{kind}_12_6.pkl","rb")); ref={r[0]:float(r[3][0].mean()) for r in full["rows"] if r[1]=="all"}
    arms=ARMS[kind]; rows=[]
    for p,n,sl,h in G:
        e=errors(h[None],n,12,kind,6,M,gp)[0]; e[0]=np.nan; w=e[arms.index("last_value")].copy(); w[11:]=e[arms.index("interp"),11:]; rows.append((p,n,sl,np.r_[e,w[None]]))
    ar=arms+["wait"]
    for name,sel in (("all",lambda n:True),("10_25min_missing",lambda n:n<=5),("30_180min_missing",lambda n:n>=6)):
        q=[r for r in rows if sel(r[1])]; ps=sorted({r[0] for r in q}); A=np.array([np.mean([r[3] for r in q if r[0]==p],0) for p in ps]); d=np.array([p.split("_")[0] for p in ps]); Z=[]
        for _ in range(4000): Z.append(np.concatenate([rng.choice(np.where(d==u)[0],(d==u).sum()) for u in np.unique(d)]))
        Z=np.array(Z); f=lambda v:dict(est=float(v.mean()),ci=[float(z) for z in np.percentile(v[Z].mean(1),[2.5,97.5])]); wi=len(ar)-1
        out[f"{kind}_{name}"]=dict(gaps=len(q),participants=len(ps),datasets={str(u):int((d==u).sum()) for u in np.unique(d)},median_missing_min=float(np.median([5*r[1] for r in q])),rapid=int(sum(r[2]>=RAPID for r in q)),usual_error_complete=f(np.array([ref.get(p,np.nan) for p in ps])) if all(p in ref for p in ps) else float(np.nanmean([ref.get(p,np.nan) for p in ps])),
          arms={x:dict(mae_2h=f(A[:,i].mean(1)),mae_first55=f(A[:,i,:11].mean(1)),integrated_minus_wait=f((A[:,i]-A[:,wi]).sum(1)*5/60),curve=[float(z) for z in A[:,i].mean(0)]) for i,x in enumerate(ar) if x!="complete"})
json.dump(out,open(f"{O}/natural.json","w"),indent=0); print({k:(v if not isinstance(v,dict) else (v["gaps"],v["participants"],v["datasets"],{x:round(y["integrated_minus_wait"]["est"],2) for x,y in v["arms"].items()})) for k,v in out.items()})
