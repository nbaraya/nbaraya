"""P07 analysis of kill matrices. Usage: analyse.py DIR"""
import sys, pickle, json, os, numpy as np, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","05_Results"); rng = np.random.default_rng(11); MS = ["M1","M2","M3","M4","M5","M6"]
SIZES = [1,2,5,10,20,50,100,200,500,1000,2000,5000,10000]
def prep(kind):
    d = pickle.load(open(f"{sys.argv[1]}/{kind}.pkl","rb")); rows=[]
    for k,(x,o) in enumerate(zip(d["meta"],d["out"])):
        r = dict(id=k, label=x.get("id",k), **{a:x[a] for a in ("measure","operator","function","line","change","category","description") if a in x}, trivial=o is None)
        if o is not None:
            for n in o: r["n_"+n] = int((o[n]!=d["ref"][x["measure"]][n]).sum())
        rows.append(r)
    T = pd.DataFrame(rows); T["verified"] = ~T.trivial & (T[["n_synthea","n_boundary","n_witness"]].fillna(0).sum(axis=1)>0); return d, T
def p_detect(k, N, n):   # exact probability that n patients drawn without replacement include at least one of k
    from scipy.special import gammaln as g
    k = np.asarray(k,float); n = min(n,N); q = np.where(N-k>=n, np.exp(g(N-k+1)-g(np.maximum(N-k-n,0)+1)-g(N+1)+g(N-n+1)), 0.); return 1-q
def rate(c, m):
    if m=="M5": c=c[c>=0]; a=(c//1000).sum(); return (c%1000).sum()/a if a else np.nan
    a=np.isin(c,(2,3)).sum(); return (c==3).sum()/a if a else np.nan
def study(kind):
    d,T = prep(kind); ref=d["ref"]; V=T[T.verified].copy(); res={"faults":len(T),"trivial":int(T.trivial.sum()),"verified":len(V),"unwitnessed":int((~T.trivial&~T.verified).sum())}
    N={m:len(ref[m]["synthea"]) for m in MS}; elig={m:(ref[m]["synthea"]>0) for m in MS}; C={m:len(ref[m]["boundary"]) for m in MS}; NW=len(ref["M1"]["witness"])
    res["sizes"]={"synthea_total":N["M1"],"eligible":{m:int(elig[m].sum()) for m in MS},"boundary":C}
    kE=[int(((d["out"][i][ "synthea"]!=ref[m]["synthea"])&elig[m]).sum()) for i,m in zip(V.id,V.measure)]; V["n_eligible"]=kE
    V["C"]=(V.n_boundary>0).astype(float)
    def at(f): return np.array([f(r) for r in V.itertuples()])
    V["A"]=at(lambda r:p_detect(r.n_synthea,N[r.measure],C[r.measure])); V["B"]=at(lambda r:p_detect(r.n_eligible,elig[r.measure].sum(),C[r.measure])); V["E"]=at(lambda r:p_detect(r.n_witness,NW,C[r.measure]))
    V["D"]=at(lambda r:1-(1-p_detect(r.n_eligible,elig[r.measure].sum(),C[r.measure]//2))*(1-p_detect(r.n_boundary,C[r.measure],C[r.measure]-C[r.measure]//2)))
    V["Afull"]=(V.n_synthea>0).astype(float)
    g=[V.index[V.measure==m] for m in MS]; cols=["A","B","C","D","E","Afull"]; M=V[cols]; bs=[]
    for _ in range(2000): bs.append(M.loc[np.concatenate([rng.choice(i,len(i)) for i in g])].mean().values)
    bs=np.array(bs); q=lambda v:[float(x) for x in np.percentile(v,[2.5,97.5])]
    res["detection"]={c:{"est":float(M[c].mean()),"ci":q(bs[:,i])} for i,c in enumerate(cols)}
    for a,b in (("C","A"),("C","B"),("C","D"),("C","E"),("C","Afull")): res[f"{a}-{b}"]={"est":float((M[a]-M[b]).mean()),"ci":q(bs[:,cols.index(a)]-bs[:,cols.index(b)])}
    res["C_all_including_unwitnessed"]={c:float(M[c].sum()/(~T.trivial).sum()) for c in cols}
    # witnesses found only by the boundary suite would inflate C: repeat with faults witnessed independently of it
    I=V[(V.n_synthea>0)|(V.n_witness>0)]; res["independent_witness_only"]={"n":len(I),**{c:float(I[c].mean()) for c in cols}}
    if kind=="heldout":     # addendum v1.2: faults close to single-token edits, removed as a sensitivity analysis
        near={"M1-H01","M2-H01","M3-H01","M4-H01","M6-H01","M1-H15","M4-H02","M5-H11","M5-H16","M6-H07"}; assert near<=set(V.label), near-set(V.label)
        K=V[~V.label.isin(near)]; res["without_near_single_token"]={"n":len(K),**{c:float(K[c].mean()) for c in cols}}
    res["found_by"]={"boundary_only_vs_full_synthea":int(((V.C==1)&(V.Afull==0)).sum()),"full_synthea_only":int(((V.C==0)&(V.Afull==1)).sum()),"neither":int(((V.C==0)&(V.Afull==0)).sum())}
    V.groupby("measure")[cols].mean().assign(n=V.groupby("measure").size(),suite=pd.Series(C)).to_csv(f"{OUT}/{kind}_by_measure.csv")
    key="operator" if kind=="systematic" else "category"; V.groupby(key)[cols].mean().assign(n=V.groupby(key).size()).sort_values("n",ascending=False).to_csv(f"{OUT}/{kind}_by_{key}.csv")
    cur=[]
    for n in SIZES+[N["M1"]]:
        cur.append(dict(n=n,A=at(lambda r:p_detect(r.n_synthea,N[r.measure],n)).mean(),B=at(lambda r:p_detect(r.n_eligible,elig[r.measure].sum(),n)).mean(),C=at(lambda r:p_detect(r.n_boundary,C[r.measure],n)).mean(),E=at(lambda r:p_detect(r.n_witness,NW,n)).mean()))
    pd.DataFrame(cur).to_csv(f"{OUT}/{kind}_curves.csv",index=False)
    # aggregate-rate comparison on the whole synthetic population
    ag=[]
    for r in V.itertuples():
        m=r.measure; o=d["out"][r.id]; e=ref[m]
        for pool in ("synthea","boundary"): 
            a,b=rate(o[pool],m),rate(e[pool],m); crash=bool((o[pool]==-1).any()); ag.append(dict(id=r.id,measure=m,pool=pool,diff=np.inf if (crash or np.isnan(a)!=np.isnan(b)) else abs(a-b),n_wrong=getattr(r,"n_"+pool)))
    G=pd.DataFrame(ag); G.to_csv(f"{OUT}/{kind}_aggregate.csv",index=False)
    res["aggregate"]={p:{str(t):float((g_["diff"]>t+1e-12).mean()) for t in (0,.001,.01,.05)} for p,g_ in G.groupby("pool")}
    S=G[(G.pool=="synthea")&(G.n_wrong>0)]; res["masked_by_rate"]={"exposed_at_patient_level":len(S),"rate_changes_le_1pp":int((S["diff"]<=.01).sum()),"rate_identical":int((S["diff"]<=1e-12).sum()),"max_patients_misclassified_with_le_1pp":int(S[S["diff"]<=.01].n_wrong.max())}
    # median number of random patients needed for 50/95% chance per fault, among those exposable by Synthea
    V.drop(columns=["trivial","verified"]).to_csv(f"{OUT}/{kind}_faults.csv",index=False); T[~T.trivial&~T.verified].to_csv(f"{OUT}/{kind}_unwitnessed.csv",index=False)
    c_mean=V.C.mean(); need={}
    for s,kcol in (("A","n_synthea"),("B","n_eligible")):
        need[s]=next((n for n in range(50,N["M1"]+1,50) if np.mean([p_detect(getattr(r,kcol),N[r.measure] if s=="A" else elig[r.measure].sum(),n) for r in V.itertuples()])>=c_mean),None)
    res["patients_needed_to_match_C"]=need; return res
if __name__=="__main__":
    R={}
    for k in ("systematic","heldout"):
        if os.path.exists(f"{sys.argv[1]}/{k}.pkl"): R[k]=study(k)
    json.dump(R,open(f"{OUT}/results.json","w"),indent=1); print(json.dumps(R,indent=0)); 
    for k in R:
        for f in ("by_measure","curves"): print(pd.read_csv(f"{OUT}/{k}_{f}.csv").round(3).to_string())
