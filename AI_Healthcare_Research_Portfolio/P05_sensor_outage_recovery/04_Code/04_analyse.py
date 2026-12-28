"""Usage: 04_analyse.py WORK/test RESULTS. Participants are the unit: each participant's episodes are averaged first, then participants are averaged.
Bootstrap: 4000 resamples of participants within data set."""
import sys,glob,json,pickle,csv,numpy as np
I,O=sys.argv[1:3]; B=4000; DT=5/60
Q={}
for f in glob.glob(f"{I}/part_*.pkl"): q=pickle.load(open(f,"rb")); Q[q["L"],q["kind"],q["n"],q["h"]]=q
def cube(key,stratum,sq=False):
    q=Q[key]; r=[x for x in q["rows"] if x[1]==stratum]; A=np.array([x[4 if sq else 3] for x in r],float); L=key[0]; ar=list(q["arms"])
    w=A[:,ar.index("complete")].copy(); w[:,:L-1]=A[:,ar.index("last_value"),:L-1]; A=np.concatenate([A,w[:,None]],1)      # waiting: last value until the window is complete
    return [x[0] for x in r],np.array([x[2] for x in r]),ar+["wait"],A
def boot(pid,seed=1):
    g=np.random.default_rng(seed); ds=np.array([p.split("_")[0] for p in pid]); W=np.zeros((B,len(pid)),np.float32)
    for d in np.unique(ds):
        i=np.where(ds==d)[0]; c=g.multinomial(len(i),np.full(len(i),1/len(i)),size=B); W[:,i]=c
    return W/W.sum(1,keepdims=True)
ci=lambda v:[float(x) for x in np.nanpercentile(v,[2.5,97.5])]
def est(v,W): return dict(est=float(v.mean()),ci=ci(W@v))
def block(key,stratum="all",keep=None):
    pid,n,ar,A=cube(key,stratum)
    if keep: m=[p.split("_")[0] in keep for p in pid]; pid=[p for p,z in zip(pid,m) if z]; n=n[m]; A=A[m]
    W=boot(pid); L=key[0]; ref=A[:,0]; X=A-ref[:,None]; J=X.sum(2)*DT; o=dict(participants=len(pid),episodes=int(n.sum()),reference_mae=est(ref.mean(1),W),arms={}); wi=ar.index("wait"); ii=ar.index("interp")
    cur=X.mean(0); lim=.1*ref.mean(); bc=np.einsum("bp,pak->bak",W,X); bl=.1*(W@ref.mean(1))
    def rec(c,l): z=np.where(c>l)[0]; return 5*int(z[-1]+1) if len(z) else 0     # minutes after reconnection from which excess stays at or below 10% of the reference error
    best=[a for a in range(len(ar)) if ar[a] not in("complete","last_value")]; T=W@J; win=np.array(best)[T[:,best].argmin(1)]
    for i,a in enumerate(ar):
        o["arms"][a]=dict(integrated=est(J[:,i],W),minus_wait=est(J[:,i]-J[:,wi],W),minus_interp=est(J[:,i]-J[:,ii],W),minus_last=est(J[:,i]-J[:,1],W),share_no_forecast=(L-1)/24 if a=="wait" else 0.,
          mae_first=est(A[:,i,0],W),excess_first=est(X[:,i,0],W),mae_before_window=est(A[:,i,:L-1].mean(1),W),recovery_min=dict(est=rec(cur[i],lim),ci=ci(np.array([rec(bc[b,i],bl[b]) for b in range(B)]))),
          recovery_margin5=rec(cur[i],lim/2),recovery_margin20=rec(cur[i],lim*2),p_best=float((win==i).mean()),participants_better_than_wait=float((J[:,i]<J[:,wi]).mean()),curve=[float(x) for x in cur[i]],curve_lo=[float(x) for x in np.percentile(bc[:,i],2.5,axis=0)],curve_hi=[float(x) for x in np.percentile(bc[:,i],97.5,axis=0)])
    o["wait_error_when_issued"]=est(A[:,wi,L-1:].mean(1),W); o["reference_curve"]=[float(x) for x in ref.mean(0)]; o["last_value_curve"]=[float(x) for x in A[:,1].mean(0)]
    o["wait_score_if_missing_counts_zero"]=dict(est=0.0); return o
R={}
for L,kind,n,h in sorted(Q):
    for s in("all","rapid","steady"): R[f"L{12 if L==12 else L}_{kind}_{n*5}_{h*5}_{s}"]=block((L,kind,n,h),s)
P=(12,"gb",12,6); R["primary"]=R["L12_gb_60_30_all"]
R["ds_diabetes_free_or_mixed"]=block(P,keep=["colas","hall","bigideas"])
for d in sorted({x[0].split("_")[0] for x in Q[P]["rows"]}): R[f"ds_{d}"]=block(P,keep=[d])
# rapid minus steady, paired within participants who have both
R["rapid_minus_steady"]={}
for n in(3,6,12,24):
    k=(12,"gb",n,6); a,_,ar,A=cube(k,"rapid"); b,_,_,C=cube(k,"steady"); c=[p for p in a if p in b]; Z=A[[a.index(p) for p in c]]-C[[b.index(p) for p in c]]; W=boot(c)
    R["rapid_minus_steady"][str(n*5)]=dict(participants=len(c),**{x:est(((Z[:,i]-Z[:,0]).sum(1))*DT,W) for i,x in enumerate(ar)})
# root-mean-square version of the primary outcome
pid,_,ar,A=cube(P,"all",True); W=boot(pid); m=np.sqrt(A.mean(0)); bm=np.sqrt(np.einsum("bp,pak->bak",W,A))
R["rmse"]={x:dict(est=float((m[i]-m[0]).sum()*DT),ci=ci((bm[:,i]-bm[:,0]).sum(1)*DT)) for i,x in enumerate(ar)}
json.dump(R,open(f"{O}/results.json","w"),indent=0,default=float)
w=csv.writer(open(f"{O}/summary.csv","w")); w.writerow("setting participants episodes arm integrated lo hi minus_wait mw_lo mw_hi recovery_min p_best".split())
for s,r in R.items():
    if "arms" in r:
        for a,x in r["arms"].items(): w.writerow([s,r["participants"],r["episodes"],a]+[round(v,4) for v in(x["integrated"]["est"],*x["integrated"]["ci"],x["minus_wait"]["est"],*x["minus_wait"]["ci"])]+[x["recovery_min"]["est"],x["p_best"]])
