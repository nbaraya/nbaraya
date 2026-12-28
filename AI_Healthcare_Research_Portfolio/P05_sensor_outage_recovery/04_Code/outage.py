"""Outage strategies. All index arithmetic is in 5-minute steps. An outage removes n readings s..s+n-1; the first new reading is r=s+n.
At forecast time t=r+k only readings up to t are used."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
PRE=24; POST=24; HMAX=12; LMAX=24; DUR=(3,6,12,24); HOR=(6,12); RAPID=1.0
clip=lambda x:np.clip(x,40,400)
def segments(a): return [(p,d,x.g.values) for (p,d,_),x in a.groupby(["pid","ds","seg"],sort=False) if len(x)>=30]
# ---------- covariance for the Gaussian process, from training participants
def matern(d,l,nu):
    z=np.sqrt(2*nu)*np.abs(d)/l; return np.exp(-z)*(1+z if nu==1.5 else 1+z+z*z/3)
def fit_gp(S,maxlag=48):
    from scipy.optimize import least_squares
    num=np.zeros(maxlag+1); den=np.zeros(maxlag+1)
    for _,_,g in S:
        for h in range(1,min(maxlag,len(g)-1)+1): d=g[h:]-g[:-h]; num[h]+=(d*d).sum(); den[h]+=len(d)
    v=num[1:]/den[1:]/2; h=np.arange(1,maxlag+1); best=None
    for nu in (1.5,2.5):
        f=lambda p:(np.exp(p[2])+np.exp(p[0])*(1-matern(h,np.exp(p[1]),nu)))/v-1
        q=least_squares(f,[np.log(v[-1]),np.log(12),np.log(1.)])
        if best is None or q.cost<best[0]: best=(q.cost,dict(var=float(np.exp(q.x[0])),length=float(np.exp(q.x[1])),noise=float(np.exp(q.x[2])),nu=nu))
    return best[1]
def krige(obs,new,gp):
    """Ordinary-kriging weights: unknown constant mean, observations with noise."""
    obs=np.asarray(obs,float); new=np.asarray(new,float); m=len(obs)
    K=gp["var"]*matern(obs[:,None]-obs[None],gp["length"],gp["nu"])+gp["noise"]*np.eye(m)
    A=np.ones((m+1,m+1)); A[:m,:m]=K; A[m,m]=0; b=np.ones((m+1,len(new))); b[:m]=gp["var"]*matern(obs[:,None]-new[None],gp["length"],gp["nu"])
    return np.linalg.solve(A,b)[:m]                    # m x new
# ---------- windows
def window(H,n,k,L,fill,gp=None):
    """H: episodes x (PRE+n+POST+HMAX) complete readings, outage at columns PRE..PRE+n-1. Returns window at t (oldest first) and its mask.
    The hidden readings are blanked first, so no strategy can see them."""
    t=PRE+n+k; X=H[:,:t+1].copy(); full=X.copy() if fill=="complete" else None; X[:,PRE:PRE+n]=np.nan
    c=np.arange(t-L+1,t+1); miss=(c>=PRE)&(c<PRE+n)
    if fill=="complete": return full[:,c],miss
    W=X[:,c]
    if fill!="none" and miss.any():
        j=c[miss]; a=X[:,[PRE-1]]; b=X[:,[PRE+n]]
        if fill=="ffill": W[:,miss]=a
        elif fill=="interp": W[:,miss]=a+(b-a)*(j-PRE+1)/(n+1)
        elif fill=="gp_online": W[:,miss]=X[:,:PRE]@krige(np.arange(PRE),j,gp)
        elif fill=="gp_revised": o=np.r_[0:PRE,PRE+n:t+1]; W[:,miss]=X[:,o]@krige(o,j,gp)
    return W,miss
def feats(W): return np.c_[W[:,:-1]-W[:,[-1]],W[:,-1]]
def ind_feats(W,miss,n,k,L):
    m=np.broadcast_to(miss[:-1].astype(float),(len(W),L-1)); any_=miss.any(); o=np.ones((len(W),1))
    return np.c_[feats(W),m,o*(min(k,L-1) if any_ else L-1),o*(n if any_ else 0)]
def pat_feats(H,n,k):
    t=PRE+n+k; g=H[:,t]; a=H[:,PRE-1]; r=H[:,PRE+n]
    return np.c_[H[:,PRE+n:t]-g[:,None],a-g,(r-a)/(n+1),H[:,PRE-7:PRE-1]-a[:,None],np.full(len(H),float(n)),g]
class Ridge:
    def __init__(s,lam=1e-3): s.lam=lam
    def fit(s,X,y):
        s.m=X.mean(0); s.s=X.std(0); s.s[s.s<1e-9]=1; Z=(X-s.m)/s.s; s.b0=y.mean()
        s.b=np.linalg.solve(Z.T@Z/len(Z)+s.lam*np.eye(Z.shape[1]),Z.T@(y-s.b0)/len(Z)); return s
    def predict(s,X): return (X-s.m)/s.s@s.b+s.b0
def GB(): return HistGradientBoostingRegressor(max_iter=200,learning_rate=0.06,max_leaf_nodes=31,min_samples_leaf=100,random_state=0,early_stopping=False)
def cut(S,n,step=1,offset=0):
    """All eligible episodes: PRE complete readings before, n removed, POST+HMAX complete after."""
    M=PRE+n+POST+HMAX; H=[];P=[]
    for p,d,g in S:
        i=np.arange(offset,len(g)-M+1,step)
        if len(i): H.append(g[i[:,None]+np.arange(M)]); P+= [p]*len(i)
    return (np.concatenate(H) if H else np.zeros((0,M))),np.array(P)
def fit_all(S,L,kinds,horizons,gp,seed=5,log=print):
    """Train every model on training segments. Outages in training have lengths 2..30, not only the tested lengths."""
    rng=np.random.default_rng(seed); X0=[];Y0=[]
    for _,_,g in S:
        i=np.arange(0,len(g)-L-HMAX+1)
        if len(i): X0.append(g[i[:,None]+np.arange(L)]); Y0.append(np.stack([g[i+L-1+h] for h in horizons],1))
    X0=np.concatenate(X0); Y0=np.concatenate(Y0); Y0=Y0-X0[:,[-1]]
    out={"ridge":Ridge,"gb":GB}; M={}
    parts={"ind":[],"nan":[],"ret":[]}; Ya=[]; pat={k:([],[]) for k in range(L-1)}
    for n in range(2,31):
        H,_=cut(S,n,step=5,offset=int(rng.integers(5)))
        for k in range(L-1):
            t=PRE+n+k; y=np.stack([H[:,t+h] for h in horizons],1)-H[:,[t]]; pat[k][0].append(pat_feats(H,n,k)); pat[k][1].append(y)
        ks=rng.integers(0,L-1,len(H))
        for k in range(L-1):
            q=H[ks==k]; t=PRE+n+k
            if not len(q): continue
            f,m=window(q,n,k,L,"ffill"); parts["ind"].append(ind_feats(f,m,n,k,L)); u,_=window(q,n,k,L,"none"); parts["nan"].append(ind_feats(u,m,n,k,L)); w,_=window(q,n,k,L,"interp"); parts["ret"].append(feats(w)); Ya.append(np.stack([q[:,t+h] for h in horizons],1)-q[:,[t]])
    Ya=np.concatenate(Ya); q=min(len(Ya),len(X0)); keep=rng.permutation(len(X0))[:q]; pick=rng.permutation(len(Ya))[:q]; none=np.zeros(L,bool)   # half intact, half outage
    aug={x:np.concatenate([np.concatenate(parts[x])[pick],feats(X0[keep]) if x=="ret" else ind_feats(X0[keep],none,0,L-1,L)]) for x in parts}; Ya=np.concatenate([Ya[pick],Y0[keep]])
    log("training rows",len(X0),"augmented",len(Ya),"outage-model rows per k",sum(map(len,pat[0][0])))
    for kind in kinds:
        for j,h in enumerate(horizons):
            M[kind,"std",h]=out[kind]().fit(feats(X0),Y0[:,j]); M[kind,"ret",h]=out[kind]().fit(aug["ret"],Ya[:,j]); M[kind,"ind",h]=out[kind]().fit(aug["ind" if kind=="ridge" else "nan"],Ya[:,j]); log(kind,h)
            if kind=="ridge":
                for k in range(L-1): M[kind,"pat",h,k]=Ridge().fit(np.concatenate(pat[k][0]),np.concatenate(pat[k][1])[:,j])
    return M
FILL={"ffill":"ffill","gp_online":"gp_online","interp":"interp","gp_revised":"gp_revised"}
def errors(H,n,L,kind,h,M,gp):
    """Absolute errors, episodes x arms x POST. Arms are listed in ARMS[kind]."""
    arms=ARMS[kind]; E=np.empty((len(H),len(arms),POST),np.float32)
    for k in range(POST):
        t=PRE+n+k; now=H[:,t]; y=H[:,t+h]; ae=lambda d:np.abs(clip(now+d)-y); R={}
        W,m=window(H,n,k,L,"complete"); R["complete"]=ae(M[kind,"std",h].predict(feats(W))); R["last_value"]=np.abs(now-y)
        for a,f in FILL.items(): R[a]=ae(M[kind,"std",h].predict(feats(window(H,n,k,L,f,gp)[0]))) if m.any() else R["complete"]
        u,_=window(H,n,k,L,"ffill" if kind=="ridge" else "none"); R["indicators"]=ae(M[kind,"ind",h].predict(ind_feats(u,m,n,k,L)))
        w,_=window(H,n,k,L,"interp"); R["retrained"]=ae(M[kind,"ret",h].predict(feats(w)))
        if kind=="ridge": R["submodels"]=ae(M[kind,"pat",h,k].predict(pat_feats(H,n,k))) if k<L-1 else R["complete"]
        for i,a in enumerate(arms): E[:,i,k]=R[a]
    return E
ARMS={"ridge":["complete","last_value","ffill","gp_online","interp","gp_revised","indicators","retrained","submodels"]}; ARMS["gb"]=ARMS["ridge"][:-1]
