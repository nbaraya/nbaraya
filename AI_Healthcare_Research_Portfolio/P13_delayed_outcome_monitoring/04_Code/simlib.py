"""Stream simulator and monitors. Everything about time, delay, missingness and drift is SIMULATED."""
import numpy as np
from scipy.stats import gamma
T, TAU, HOR, AMAX, W, NEVER = 515, 150, 365, 120, 60, 999
MON = ["oracle_cusum","complete_cusum","maturity_cusum","adjusted_cusum","adj_nolag_cusum","adj_fullasc_cusum",
       "oracle_oe","complete_oe","maturity_oe","adjusted_oe"]
logit = lambda p: np.log(p/(1-p)); expit = lambda x: 1/(1+np.exp(-x))
BASE = dict(proc="event_first", lag=5.0, asc1=0.90, asc0=0.95)

def lag_pmf(mean, sd):
    k=np.arange(AMAX+1)
    if mean==0: return (k==0).astype(float)
    a=(mean/sd)**2; s=sd**2/mean
    return gamma.cdf(k+.5,a,scale=s)-np.where(k>0,gamma.cdf(k-.5,a,scale=s),0)
def conv(*ps):
    r=ps[0]
    for q in ps[1:]: r=np.convolve(r,q)
    out=r[:AMAX+1].copy(); out[AMAX]+=1-out.sum(); return out          # delays > AMAX are set to AMAX
def delay_pmfs(proc, lag):
    """pmf of delay, given that the label eventually arrives, for events and non-events"""
    L=lag_pmf(lag,.8*lag); U=np.zeros(AMAX+1); U[1:31]=1/30; c30=np.zeros(AMAX+1); c30[30]=1
    if proc=="event_first": return conv(U,L), conv(c30,L)
    if proc=="same_delay":  return conv(U,L), conv(U,L)
    if proc=="event_late":  return conv(c30,L,lag_pmf(20,10)), conv(c30,L)
    raise ValueError(proc)
def maturity_M(proc, lag=5.0):
    return int(max(np.searchsorted(np.cumsum(f),.95) for f in delay_pmfs(proc,lag)))

def simulate(pool, n, lam, seed, proc="event_first", OR=1.0, ramp=0, prev=1.0, casemix=0.0, feed=0.0,
             vol=1.0, lag2=None, asc2=None, chunk=None, return_patients=False, misspec=True, M=None, hook=None):
    """returns running maximum of each monitor over days TAU..TAU+HOR-1: array (n, len(MON), HOR)"""
    rng=np.random.default_rng(seed); y0,p0=pool["y"].astype(np.int8),pool["p"]
    m=len(p0); cdf=lambda w: np.cumsum(w)/np.sum(w)
    w2=np.exp(casemix*logit(p0))*np.where(y0==1,prev,1.0); c2=cdf(w2); weighted=(casemix!=0 or prev!=1)
    f1,f0=delay_pmfs(proc,5.0); M=M or maturity_M(proc)
    def surv(f1,f0,a1,a0): return 1-a1*np.cumsum(f1), 1-a0*np.cumsum(f0)
    g1,g0=delay_pmfs(proc,0.0)
    variants=[surv(f1,f0,.90,.95),surv(g1,g0,.90,.95),surv(f1,f0,1.,1.)]
    if not misspec: variants=variants[:1]
    F1asc=.90*np.cumsum(f1)
    chunk=chunk or max(5,int(100*30/lam)); out=[]
    for st in range(0,n,chunk):
        ns=min(chunk,n-st); rate=np.full(T,float(lam)); rate[TAU:]*=vol
        N=rng.poisson(np.broadcast_to(rate,(ns,T))); cell=np.repeat(np.arange(ns*T),N.ravel()); day=cell%T; q=len(cell); post=day>=TAU
        i=rng.integers(0,m,q)
        if weighted: i[post]=np.searchsorted(c2,rng.random(post.sum())).clip(0,m-1)
        y=y0[i].copy(); p=p0[i].copy()
        if OR!=1:
            lor=np.log(OR)*(np.clip((day-TAU+1)/ramp,0,1) if ramp else 1.0)*post
            pn=expit(logit(p)+lor); y[(y==0)&(rng.random(q)<(pn-p)/(1-p))]=1
        if feed>0:
            s=post&(rng.random(q)<feed); p[s]=p0[rng.integers(0,m,s.sum())]
        lagm=np.full(q,5.0); 
        if lag2 is not None: lagm[post]=lag2
        a1=np.full(q,.90)
        if asc2 is not None: a1[post]=asc2
        def G(mean,sd): return np.rint(rng.gamma((mean/sd)**2,sd**2/mean))
        L=G(lagm,.8*lagm); U=rng.integers(1,31,q)
        if proc=="event_first": D=np.where(y==1,U,30)+L
        elif proc=="same_delay": D=U+L
        else: D=30+L+np.where(y==1,G(np.full(q,20.),np.full(q,10.)),0)
        D=np.minimum(D,AMAX).astype(np.int64); D[rng.random(q)>=np.where(y==1,a1,.95)]=NEVER
        if return_patients: return cell,day,y,p,D,ns
        if hook: out.append(hook(ns,cell,day,y,p,D)); continue
        out.append(monitors(ns,cell,day,y,p,D,M,variants,F1asc))
    return np.concatenate(out)

def monitors(ns,cell,day,y,p,D,M,variants,F1asc):
    nc=ns*T; bc=lambda c,w: np.bincount(c,w,minlength=nc)[:nc].reshape(ns,T)
    pp=expit(logit(p)+np.log(1.5)); w=np.where(y==1,np.log(pp/p),np.log((1-pp)/(1-p)))
    lab=D<NEVER
    inc=[bc(cell,w)]
    k=lab&(day+D<T); arr=bc(cell[k]+D[k],w[k]); inc.append(arr)
    k=(D<=M)&(day+M<T); inc.append(bc(cell[k]+M,w[k]))
    # full observed-data likelihood: running total of arrived scores + pending contributions
    tot=[np.zeros((ns,T)) for _ in variants]; c,d,DD,P,PP=cell,day,D,p,pp
    for a in range(AMAX+1):
        k=(DD>a)&(d+a<T); c,d,DD,P,PP=c[k],d[k],DD[k],P[k],PP[k]
        for j,(S1,S0) in enumerate(variants):
            if S1[a]+S0[a]<=1e-12: continue
            s1,s0=S1[a],S0[a]; e=bc(c+a,np.log((PP*(s1-s0)+s0)/(P*(s1-s0)+s0))); tot[j]+=e
            if a==AMAX: tot[j]+=np.cumsum(e,1)-e        # never-arriving labels: contribution frozen
    A=np.cumsum(arr,1)
    for t in tot: inc.append(np.diff(t+A,axis=1,prepend=0))
    while len(inc)<6: inc.append(inc[3])      # misspecified variants not requested: copies of the correct chart, never reported
    inc=np.stack(inc,1); S=np.zeros(inc.shape[:2]); cu=np.empty(inc.shape,np.float32)
    for t in range(T): S=np.maximum(0,S+inc[:,:,t]); cu[:,:,t]=S
    # rolling observed:expected over prediction cohorts
    def tab(wt):
        k=lab; return np.cumsum(np.bincount(cell[k]*(AMAX+1)+D[k],wt[k],minlength=nc*(AMAX+1)).reshape(ns,T,AMAX+1),2)
    CE,CP=tab(y.astype(float)),tab(p); Pall,Yall=bc(cell,p),bc(cell,y.astype(float))
    O=np.zeros((4,ns,T)); E=np.zeros((4,ns,T))
    for h in range(W):
        s=slice(0,T-h); t=slice(h,T)
        O[0][:,t]+=Yall[:,s]; E[0][:,t]+=Pall[:,s]
        O[1][:,t]+=CE[:,s,h]; E[1][:,t]+=CP[:,s,h]
        O[3][:,t]+=CE[:,s,h]; E[3][:,t]+=Pall[:,s]*F1asc[h]
        s=slice(0,T-h-M); t=slice(h+M,T)
        O[2][:,t]+=CE[:,s,M]; E[2][:,t]+=CP[:,s,M]
    oe=np.where(E>0,O/np.maximum(E,1e-9),0).transpose(1,0,2).astype(np.float32)
    s=np.concatenate([cu,oe],1)[:,:,TAU:TAU+HOR]
    return np.maximum.accumulate(s,2)
