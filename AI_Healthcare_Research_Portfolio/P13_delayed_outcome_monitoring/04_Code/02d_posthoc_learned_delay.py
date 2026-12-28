"""POST HOC (protocol addition 4): delay-adjusted charts with the delay distribution estimated from recorded dates.
usage: 02d_posthoc_learned_delay.py TMP run A|B   (two halves) ; 02d_posthoc_learned_delay.py TMP analyse"""
import sys,os,json,zlib,importlib.util,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import simlib as S
from simlib import T,AMAX,W,NEVER,TAU,HOR
V,START=60,120; A1=AMAX+1
f1,f0=S.delay_pmfs("event_first",5.0); F1,F0=np.cumsum(f1),np.cumsum(f0)
def learn(N):
    """N[stream, prediction day, delay] counts of labels -> F[stream, day t, delay a], using arrivals on days t-V+1..t only"""
    ns=N.shape[0]; num=np.zeros((ns,T,A1),np.float32); den=np.zeros_like(num)
    c1=np.cumsum(N,1); c2=np.cumsum(np.cumsum(N,2),1)
    for a in range(A1):                                   # prediction days t-a-V+1 .. t-a : their label with delay a arrives in the window
        for c,o in((c1,num),(c2,den)):
            o[:,a:,a]=c[:,:T-a,a]; o[:,a+V:,a]-=c[:,:T-a-V,a]
    r=1-np.divide(num,den,out=np.zeros_like(num),where=den>0)
    P=np.cumprod(r[:,:,::-1],2)[:,:,::-1]; F=np.ones_like(P); F[:,:,:-1]=P[:,:,1:]; return F   # F(a)=prod_{b>a}
def hook(ns,cell,day,y,p,D):
    nc=ns*T; bc=lambda c,w=None: np.bincount(c,w,minlength=nc)[:nc].reshape(ns,T)
    lab=D<NEVER; N=lambda k: np.bincount(cell[k]*A1+D[k],minlength=nc*A1).reshape(ns,T,A1).astype(np.float32)
    E=N(lab&(y==1)); Fe=learn(E); Fe[:,:START]=F1; Fn=learn(N(lab&(y==0))); Fn[:,:START]=F0
    S1=(1-.90*Fe).reshape(nc,A1); S0=(1-.95*Fn).reshape(nc,A1)
    q=S.expit(S.logit(p)+np.log(1.5)); w=np.where(y==1,np.log(q/p),np.log((1-q)/(1-p)))
    k=lab&(day+D<T); arr=np.cumsum(bc(cell[k]+D[k],w[k]),1); tot=np.zeros((ns,T)); c,d,DD,P,Q=cell,day,D,p,q
    for a in range(A1):
        k=(DD>a)&(d+a<T); c,d,DD,P,Q=c[k],d[k],DD[k],P[k],Q[k]; s1,s0=S1[c+a,a],S0[c+a,a]
        e=bc(c+a,np.log((Q*(s1-s0)+s0)/(P*(s1-s0)+s0))); tot+=e
        if a==AMAX: tot+=np.cumsum(e,1)-e
    inc=np.diff(tot+arr,axis=1,prepend=0); cu=np.zeros((ns,T)); s=np.zeros(ns)
    for t in range(T): s=np.maximum(0,s+inc[:,t]); cu[:,t]=s
    CE=np.cumsum(E,2); Pa=bc(cell,p); O=np.zeros((ns,T)); X=np.zeros((ns,T))
    for h in range(W): O[:,h:]+=CE[:,:T-h,h]; X[:,h:]+=Pa[:,:T-h]*.90*Fe[:,h:,h]
    r=np.stack([cu,np.where(X>0,O/np.maximum(X,1e-9),0)],1)[:,:,TAU:TAU+HOR].astype(np.float32); return np.maximum.accumulate(r,2)
SETS=[("none","cal",2000),("step15","alt",1000),("slower","alt",1000),("none","chk",1000),("faster","alt",1000),("vol_up","alt",1000),("vol_down","alt",1000),("asc_up","alt",1000),("asc_down","alt",1000),("step15+slower","alt",1000)]
def main():
    TMP=sys.argv[1]; pool=np.load(f"{TMP}/pool_diabetes_0.npz")
    sp=importlib.util.spec_from_file_location("sim2",f"{H}/02_simulate.py"); A=importlib.util.module_from_spec(sp); mode=sys.argv[2:]; sys.argv=[sys.argv[0],TMP,"-"]; sp.loader.exec_module(A)
    nm=lambda s,r: f"diabetes-0-30-event_first-{s}-{r}"; fn=lambda s,r: f"{TMP}/learn/{s}-{r}.npy"; os.makedirs(f"{TMP}/learn",exist_ok=True)
    if mode[0]=="run":
        for s,r,n in SETS[{"A":0,"B":1}[mode[1]]::2]:
            if not os.path.exists(fn(s,r)): np.save(fn(s,r),S.simulate(pool,n,30,zlib.crc32(nm(s,r).encode()),hook=hook,**A.SC[s])); print(s,r,flush=True)
        return
    rng=np.random.default_rng(21); mi=[S.MON.index("adjusted_cusum"),S.MON.index("adjusted_oe")]; names=["learned_cusum","learned_oe","known_cusum","known_oe"]
    def get(s,r,n): return np.concatenate([np.load(fn(s,r)),np.load(f"{TMP}/sim/{nm(s,r)}.npy",mmap_mode="r")[:n,mi]],1)
    c=get(*SETS[0])[:,:,-1]; h=np.quantile(c,.9,axis=0); hb=np.stack([np.quantile(c[rng.integers(0,len(c),len(c))],.9,axis=0) for _ in range(1000)]); out=dict(window_days=V,streams=1000,calibration_streams=len(c),limits=dict(zip(names,h.tolist())))
    ci=lambda v:[float(z) for z in np.quantile(v,[.025,.975])]
    for s,r,n in SETS[1:]:
        x=get(s,r,n); d=np.minimum((x<=h[None,:,None]).sum(2)+1,365); a=x[:,:,-1]>h; rb=np.empty((1000,4)); pb=np.empty((1000,4))
        for b in range(1000):
            w=np.bincount(rng.integers(0,n,n),minlength=n); k=(x<=hb[b][None,:,None]).sum(2); rb[b]=w@np.minimum(k+1,365)/n; pb[b]=w@(k<365)/n
        o={m:dict(rmdt=float(d[:,i].mean()),rmdt_ci=ci(rb[:,i]),p365=float(a[:,i].mean()),p365_ci=ci(pb[:,i])) for i,m in enumerate(names)}
        for i,m in enumerate(names): o[m]["alarmed_by_day"]={str(t):float((x[:,i,t-1]>h[i]).mean()) for t in(30,45,60,75,90,120,180,365)}
        for i,m in((0,"cusum"),(1,"oe")): o["learned_minus_known_"+m]=dict(estimate=float((d[:,i]-d[:,i+2]).mean()),ci=ci(rb[:,i]-rb[:,i+2]))
        out[s]=o; print(s,{m:(round(v.get("rmdt",v.get("estimate")),1),round(100*v.get("p365",0),1)) for m,v in o.items()},o["learned_cusum"]["alarmed_by_day"],o["known_cusum"]["alarmed_by_day"],flush=True)
    acc=[]                                                # how fast the estimate learns a slowdown (100 streams, descriptive)
    def look(ns,cell,day,y,p,D):
        for v in(0,1): k=(D<NEVER)&(y==v); acc.append(learn(np.bincount(cell[k]*A1+D[k],minlength=ns*T*A1).reshape(ns,T,A1).astype(np.float32)).mean(0))
        return np.zeros((ns,1,1))
    S.simulate(pool,100,30,5,hook=look,lag2=15.0); n0=np.cumsum(S.delay_pmfs("event_first",15.)[1])
    out["nonevent_share_arrived_by_day43"]=dict(assumed_old=float(F0[43]),true_new=float(n0[43]),estimated={str(d):float(acc[0][TAU+d,43]) for d in(0,45,60,75,90,105,120)})
    json.dump(out,open(f"{H}/../05_Results/posthoc_learned_delay.json","w"),indent=1)
if __name__=="__main__": main()
