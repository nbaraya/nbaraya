"""Fit real risk models on real patients; write held-out (y, p) pools to a temp dir (never the repo).
usage: 01_models.py TMP SEED"""
import sys, os, json, numpy as np, pandas as pd, glob, hashlib
os.environ["OMP_NUM_THREADS"]="1"
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
TMP=sys.argv[1]; SEED=int(sys.argv[2]); rng=np.random.default_rng(1000+SEED)
P=dict(n_estimators=300,learning_rate=0.03,num_leaves=15,min_child_samples=50,subsample=0.8,subsample_freq=1,
       colsample_bytree=0.5,n_jobs=1,random_state=SEED,verbose=-1)
lg=lambda p: np.log(p/(1-p))
def diabetes():
    d=pd.read_csv(f"{TMP}/uci_x/diabetic_data.csv",na_values="?",low_memory=False)
    n0=len(d)
    d=d.sort_values("encounter_id").drop_duplicates("patient_nbr")       # one encounter per patient
    n1=len(d)
    d=d[~d.discharge_disposition_id.isin([11,13,14,19,20,21])]           # died / hospice: cannot be readmitted
    y=(d.readmitted=="<30").astype(int).values
    X=d.drop(columns=["encounter_id","patient_nbr","readmitted","weight","payer_code"]).copy()
    X["age"]=X.age.str.extract(r"\[(\d+)")[0].astype(int)
    for c in ["diag_1","diag_2","diag_3"]:
        X[c]=X[c].astype(str).str.split(".").str[0]
    for c in X.columns:
        if X[c].dtype==object or str(X[c].dtype) in("str","string") or c.endswith("_id"):
            s=X[c].astype(str); vc=s.value_counts(); X[c]=s.where(s.map(vc)>=200,"other").astype("category")
    X=X.loc[:,X.nunique()>1]
    return X,y,None,dict(rows=n0,patients=n1,eligible=len(d))
def icu():
    c=f"{TMP}/icu_features.pkl"
    if not os.path.exists(c):
        out=[]
        for s in "ab":
            for f in sorted(glob.glob(f"{TMP}/ici/{s}/**/*.txt",recursive=True)):
                t=pd.read_csv(f); t=t[t.Parameter.notna()]; r={"set":s}
                for k,v in t.groupby("Parameter").Value:
                    if k=="RecordID": r["RecordID"]=int(v.iloc[0]); continue
                    v=v[v!=-1]
                    if len(v)==0: continue
                    if k in("Age","Gender","Height","ICUType"): r[k]=v.iloc[0]; continue
                    r[k+"_first"],r[k+"_last"],r[k+"_min"],r[k+"_max"],r[k+"_mean"],r[k+"_n"]=v.iloc[0],v.iloc[-1],v.min(),v.max(),v.mean(),len(v)
                out.append(r)
        pd.DataFrame(out).to_pickle(c)
    d=pd.read_pickle(c)
    o=pd.concat([pd.read_csv(f"{TMP}/ici/Outcomes-{s}.txt") for s in "ab"])
    d=d.merge(o[["RecordID","In-hospital_death"]],on="RecordID",validate="1:1")
    y=d["In-hospital_death"].values; s=d["set"].values
    return d.drop(columns=["RecordID","set","In-hospital_death"]),y,s,dict(rows=len(d),patients=len(d),eligible=len(d))
info={}
for name,f in (("diabetes",diabetes),("icu",icu)):
    X,y,s,meta=f(); n=len(y); u=rng.permutation(n)
    if s is None: tr,ca,te=np.split(u,[int(.5*n),int(.7*n)])
    elif SEED==0:                                    # set a = development, set b = held-out pool
        a=u[s[u]=="a"]; tr,ca,te=a[:2800],a[2800:],u[s[u]=="b"]
    else: tr,ca,te=np.split(u,[int(.35*n),int(.5*n)])
    m=lgb.LGBMClassifier(**P).fit(X.iloc[tr],y[tr])
    pr=lambda i: m.predict_proba(X.iloc[i])[:,1]
    pl=LogisticRegression(C=1e6).fit(lg(pr(ca))[:,None],y[ca])
    p=np.clip(pl.predict_proba(lg(pr(te))[:,None])[:,1],1e-4,1-1e-4)
    r=LogisticRegression(C=1e6).fit(lg(p)[:,None],y[te])
    np.savez(f"{TMP}/pool_{name}_{SEED}.npz",y=y[te].astype(np.int8),p=p)
    info[name]={**meta,"train":len(tr),"calib":len(ca),"pool":len(te),"pool_events":int(y[te].sum()),
      "event_rate":float(y[te].mean()),"mean_pred":float(p.mean()),"OE":float(y[te].sum()/p.sum()),
      "auroc":float(roc_auc_score(y[te],p)),"brier":float(brier_score_loss(y[te],p)),"cal_slope":float(r.coef_[0,0]),
      "n_features":X.shape[1],"pred_q05":float(np.quantile(p,.05)),"pred_q95":float(np.quantile(p,.95))}
json.dump(info,open(f"{TMP}/models_{SEED}.json","w"),indent=1); print(json.dumps(info,indent=1))
