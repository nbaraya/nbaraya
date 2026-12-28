"""Usage: 03_run.py WORK dev|test. dev: fit on half of the training participants, look at the other half. test: fit on all training participants, evaluate test.
Each part is saved, so an interrupted run resumes."""
import sys,os,json,hashlib,time,pickle,numpy as np,pandas as pd
from outage import *
W,mode=sys.argv[1:3]; O=f"{W}/{mode}"; os.makedirs(O,exist_ok=True); a=pd.read_pickle(f"{W}/tidy.pkl"); tr=a[a.split=="train"]
if mode=="dev":
    half=tr.pid.map(lambda p:int(hashlib.sha256(("dev"+p).encode()).hexdigest(),16)%2); te=tr[half==1]; tr=tr[half==0]
else: te=a[a.split=="test"]
assert not set(tr.pid)&set(te.pid); T,E=segments(tr),segments(te); t0=time.time(); gp=fit_gp(T); json.dump(gp,open(f"{O}/gp.json","w")); print(gp)
JOBS=[(12,"ridge",n,h) for n in DUR for h in HOR]+[(12,"gb",n,h) for n in DUR for h in HOR]+[(L,"ridge",12,6) for L in (6,24)]
def models(L,kind):
    f=f"{O}/model_{L}_{kind}.pkl"
    if not os.path.exists(f): m=fit_all(T,L,[kind],HOR if L==12 else (6,),gp,log=lambda *x:print(*x,round(time.time()-t0),flush=True)); pickle.dump(m,open(f,"wb"))
    return pickle.load(open(f,"rb"))
last=None
for L,kind,n,h in JOBS:
    f=f"{O}/part_{L}_{kind}_{n}_{h}.pkl"
    if os.path.exists(f): continue
    if last!=(L,kind): M=models(L,kind); last=(L,kind)
    H,P=cut(E,n,step=3); slope=np.abs(H[:,PRE-1]-H[:,PRE-4])/15; r=slope>=RAPID; R=[]
    e=np.concatenate([errors(H[i:i+20000],n,L,kind,h,M,gp) for i in range(0,len(H),20000)])
    for p in np.unique(P):
        for s,m in (("all",P==p),("rapid",(P==p)&r),("steady",(P==p)&~r)):
            if m.any(): x=e[m]; R.append((p,s,int(m.sum()),x.mean(0),(x**2).mean(0)))
    pickle.dump(dict(L=L,kind=kind,n=n,h=h,arms=ARMS[kind],rows=R),open(f,"wb")); print(L,kind,n,h,len(H),"rapid",r.mean().round(4),round(time.time()-t0),flush=True)
