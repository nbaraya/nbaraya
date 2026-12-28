"""Known-answer, leak and broken-input tests of the study code. Usage: known_answers.py CODE WORK/test OUT.json"""
import sys,json,pickle,numpy as np
sys.path.insert(0,sys.argv[1]); from outage import *
W,O=sys.argv[2:4]; gp=json.load(open(f"{W}/gp.json")); M=pickle.load(open(f"{W}/model_12_ridge.pkl","rb"))|pickle.load(open(f"{W}/model_12_gb.pkl","rb")); T={}; g=np.random.default_rng(0)
def ok(n,c): T[n]=bool(c)
def mk(n,f): return np.stack([f(np.arange(PRE+n+POST+HMAX,dtype=float),i) for i in range(60)])
for n in DUR:
    c=mk(n,lambda t,i:np.full_like(t,80+i)); l=mk(n,lambda t,i:90+i/2+.4*t); q=mk(n,lambda t,i:110+30*np.sin(t/(5+i/10)+i)+g.normal(0,1,len(t)))
    for kind in("ridge","gb"):
        E=errors(c,n,12,kind,6,M,gp); a=ARMS[kind]; ok(f"constant glucose: every filling equals complete, n={n}, {kind}",all(np.allclose(E[:,a.index(x)],E[:,0],atol=1e-3) for x in("ffill","gp_online","interp","gp_revised")))
        E=errors(l,n,12,kind,6,M,gp); ok(f"straight line: interpolation equals complete, n={n}, {kind}",np.allclose(E[:,a.index("interp")],E[:,0],atol=.01))
        # leak: scramble hidden readings -> only 'complete' may change
        z=q.copy(); z[:,PRE:PRE+n]=g.uniform(50,300,(60,n)); A=errors(q,n,12,kind,6,M,gp); B=errors(z,n,12,kind,6,M,gp); ok(f"hidden readings do not reach any strategy, n={n}, {kind}",np.array_equal(A[:,1:],B[:,1:]) and not np.allclose(A[:,0,:5],B[:,0,:5]))
    # leak from the future: windows at t must not change when later readings change
    s=True
    for k in range(24):
        z=q.copy(); z[:,PRE+n+k+1:]=g.uniform(50,300,z[:,PRE+n+k+1:].shape)
        s&=all(np.array_equal(window(q,n,k,12,f,gp)[0],window(z,n,k,12,f,gp)[0],equal_nan=True) for f in("complete","ffill","gp_online","interp","gp_revised","none")) and np.array_equal(pat_feats(q,n,k),pat_feats(z,n,k))
    ok(f"later readings do not reach any window, n={n}",s)
    ok(f"windows identical to complete once 12 new readings exist, n={n}",all(np.array_equal(window(q,n,k,12,f,gp)[0],window(q,n,k,12,"complete")[0]) for k in range(11,24) for f in FILL.values()))
    # broken on purpose: a filling that averages in the hidden readings; the leak test must catch it
    leaky=lambda H:np.where(np.arange(PRE+n-11+1,PRE+n+1+1)-1<PRE+n,.5*window(H,n,0,12,"interp")[0]+.5*window(H,n,0,12,"complete")[0],window(H,n,0,12,"interp")[0])
    z=q.copy(); z[:,PRE:PRE+n]=g.uniform(50,300,(60,n)); ok(f"leak test catches a strategy built to cheat, n={n}",not np.array_equal(leaky(q),leaky(z)))
w=krige(np.r_[np.arange(5),np.arange(10,15)],np.arange(5,10),gp); ok("Gaussian-process weights sum to one",np.allclose(w.sum(0),1))
S=[("a","x",np.arange(200.))]; H,P=cut(S,12,3); ok("episode count and content by hand",len(H)==(200-72)//3+1 and H[1,0]==3 and H.shape[1]==72)
json.dump(dict(cases=len(T),passed=sum(T.values()),failed=[k for k,v in T.items() if not v],tests=T),open(O,"w"),indent=1); print(len(T),sum(T.values()),[k for k,v in T.items() if not v])
