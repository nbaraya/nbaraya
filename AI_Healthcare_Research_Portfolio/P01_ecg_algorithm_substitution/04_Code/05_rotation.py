"""Prespecified stability check: every fold in turn is the test fold; the preceding fold sets the threshold; 2 refits."""
import sys; exec(open("01_main.py").read().split("pairs2 =")[0]); pairs2=[("12sl","unig"),("unig","12sl")]
NJ=int(sys.argv[1]); rows=[]
def one(k,s,t,c):
    te=f==k; ca=f==(k-2)%10+1; tr=~te&~ca; idx=np.where(tr)[0]; y=Y[c].values; A,B=NAT[s,"F2"],NAT[t,"F2"]
    m=make("lgbm").fit(A[idx],y[idx]); h=thr(m.predict_proba(A[ca])[:,1],y[ca]); pn,ps=m.predict_proba(A[te])[:,1],m.predict_proba(B[te])[:,1]; r=[]
    for b in range(2):
        u=np.unique(pid[idx]); w=np.bincount(np.random.default_rng(5000+b).integers(0,len(u),len(u)),minlength=len(u)); i=np.repeat(idx,w[np.searchsorted(u,pid[idx])])
        q=make("lgbm").fit(A[i],y[i]); r.append(np.mean((q.predict_proba(A[te])[:,1]>=thr(q.predict_proba(A[ca])[:,1],y[ca]))!=(pn>=h)))
    return dict(fold=k,source=s,label=c,n=int(te.sum()),substitution=np.mean((pn>=h)!=(ps>=h)),refit=np.mean(r),auroc_native=roc_auc_score(y[te],pn),auroc_sub=roc_auc_score(y[te],ps))
R=pd.DataFrame(Parallel(n_jobs=NJ,prefer="threads")(delayed(one)(k,s,t,c) for k in range(1,11) for s,t in pairs2 for c in CLASSES)); R.to_csv(f"{OUT}/rotation.csv",index=False)
g=R.groupby("fold")[["substitution","refit","auroc_native","auroc_sub"]].mean(); g["excess"]=g.substitution-g.refit; print(g.round(4).to_string()); print(g.mean().round(4).to_dict(), g.excess.min(), g.excess.max())
