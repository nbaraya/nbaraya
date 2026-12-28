"""P01 evaluation of saved predictions: all tables and intervals."""
import sys, pickle, json
exec(open("01_main.py").read().split("pairs2 =")[0]); pairs2 = [("12sl","unig"),("unig","12sl")]
P = pickle.load(open(f"{sys.argv[1]}/p01_preds.pkl","rb"))["P"]
yt = {c: Y[c].values for c in CLASSES}; te = np.where(TE)[0]; W = np.array(list(cluster_boot(pid[te], 2000)))
Wn = W/W.sum(1,keepdims=True); res = {}
def flips(kind="lgbm", mode="spec90", mask=None):
    """per-ECG substitution flips and refit flips averaged over labels and directions"""
    S, R, per = [], [], {}
    for s,t in pairs2:
        for c in CLASSES:
            y = yt[c]; p = P[("base",kind,s,t,c)]; h = thr(p["native"][CA], y[CA], mode)
            a, b = p["native"][TE]>=h, p["sub"][TE]>=h; S.append(a!=b); per[(s,t,c)] = (a,b)
            if kind=="lgbm":
                q = []
                for k in range(20):
                    r = P[("refit",kind,s,k,c)]["native"]; q.append((r[TE]>=thr(r[CA],y[CA],mode))!=a)
                R.append(np.mean(q,0))
    return np.array(S,float), (np.array(R) if R else None), per
S,R,per = flips(); m = lambda v: float(v.mean())
def est(v): return {"est": float(v.mean()), "ci": ci(Wn@v)}
res["n"] = {"ecg": len(db), "patients": int(db.patient_id.nunique()), "train": int(TR.sum()), "cal": int(CA.sum()), "test": int(TE.sum()), "test_patients": int(len(np.unique(pid[te]))), "train_patients": int(len(np.unique(pid[TR])))}
res["primary"] = {"substitution": est(S.mean(0)), "refit": est(R.mean(0)), "excess": est(S.mean(0)-R.mean(0)), "ratio": m(S)/m(R), "any_label_flip_12sl_to_unig": est(S[:5].max(0)), "any_label_flip_unig_to_12sl": est(S[5:].max(0))}
k_=[(s_,c_) for s_,_ in pairs2 for c_ in CLASSES]
def refr(s_,c_):
    y=yt[c_]; p=P[("base","lgbm",s_,dict(pairs2)[s_],c_)]["native"]; a=p[TE]>=thr(p[CA],y[CA]); v=[np.mean((P[("refit","lgbm",s_,b,c_)]["native"][TE]>=thr(P[("refit","lgbm",s_,b,c_)]["native"][CA],y[CA]))!=a) for b in range(20)]; return [float(min(v)),float(max(v))]
res["per_label"]=[dict(source=s_,label=c_,substitution=float(S[i].mean()),ci=ci(Wn@S[i]),refit=float(R[i].mean()),refit_range=refr(s_,c_)) for i,(s_,c_) in enumerate(k_)]
res["primary_logit"] = {"substitution": est(flips("logit")[0].mean(0))}
S2,R2,_ = flips(mode="sens90"); res["sens90"] = {"substitution": est(S2.mean(0)), "refit": est(R2.mean(0)), "excess": est(S2.mean(0)-R2.mean(0))}
rows = []
for kind in ("lgbm","logit"):
    for s,t in pairs2:
        for c in CLASSES:
            y = yt[c]; p = P[("base",kind,s,t,c)]; both = P[("both",kind,s,t,c)]; h = thr(p["native"][CA],y[CA]); a = p["native"][TE]>=h; yT = y[TE]
            rec = np.full(len(y),np.nan); rec[KEEP] = LogisticRegression(C=1e6,max_iter=2000).fit(logit(p["sub"][CA])[:,None], y[CA]).predict_proba(logit(p["sub"][KEEP])[:,None])[:,1]
            hb = thr(np.r_[both["native"][CA],both["sub"][CA]], np.r_[y[CA],y[CA]])
            V = {"native":(p["native"],h,a),"substituted":(p["sub"],h,a),"threshold re-derived":(p["sub"],thr(p["sub"][CA],y[CA]),a),
                 "score recalibrated":(rec,thr(rec[CA],y[CA]),a),"quantile mapped":(p["qmap"],h,a),"paired linear map":(p["lmap"],h,a),
                 "both, source input":(both["native"],hb,both["native"][TE]>=hb),"both, target input":(both["sub"],hb,both["native"][TE]>=hb),
                 "target-native model":(P[("base",kind,t,s,c)]["native"],thr(P[("base",kind,t,s,c)]["native"][CA],y[CA]),a)}
            for name,(q,hh,ref) in V.items():
                qT = q[TE]; d = qT>=hh; sl,cit = calib(qT,yT)
                rows.append(dict(model=kind,source=s,target=t,label=c,variant=name,flip=np.mean(d!=ref),auroc=roc_auc_score(yT,qT),ap=average_precision_score(yT,qT),brier=brier_score_loss(yT,qT),slope=sl,citl=cit,sens=d[yT==1].mean(),spec=1-d[yT==0].mean(),flag=d.mean(),up=np.mean(d&~ref),down=np.mean(~d&ref),flip_tp=np.mean(~d[(yT==1)&ref]),abs_risk_change=np.mean(np.abs(qT-p["native"][TE])),risk10=np.mean(np.abs(qT-p["native"][TE])>=.10)))
T = pd.DataFrame(rows); T.to_csv(f"{OUT}/variants.csv",index=False)
# cluster CI for mean AUROC change + mitigated flips
def wauc(p,y,w):
    o=np.argsort(p,kind="stable"); p,y,w=p[o],y[o],w[o]; _,i=np.unique(p,return_inverse=True); wp=np.bincount(i,w*y); wn=np.bincount(i,w*(1-y)); return float((wp*(np.cumsum(wn)-wn/2)).sum()/(wp.sum()*wn.sum()))
dA=[]
for w in W[:1000]: dA.append(np.mean([wauc(P[("base","lgbm",s,t,c)]["sub"][TE],yt[c][TE],w)-wauc(P[("base","lgbm",s,t,c)]["native"][TE],yt[c][TE],w) for s,t in pairs2 for c in CLASSES]))
L=T[T.model=="lgbm"]; res["auroc_change"]={"est":float(L[L.variant=="substituted"].auroc.mean()-L[L.variant=="native"].auroc.mean()),"ci":ci(dA)}
res["variant_means"] = {k: g.groupby("variant")[["flip","auroc","ap","brier","slope","citl","sens","spec","flag","up","down","flip_tp","abs_risk_change","risk10"]].mean().round(5).to_dict("index") for k,g in T.groupby("model")}
res["net_vs_gross"] = {"gross_flip": m(S), "net_change_flag_rate": float(np.mean([abs(b.mean()-a.mean()) for a,b in per.values()]))}
cor=[np.mean((b==(yt[k[2]][TE]==1))[a!=b]) for k,(a,b) in per.items()]; res["flip_correct_after_substitution"]={"mean":float(np.mean(cor)),"range":[float(min(cor)),float(max(cor))]}
sub={}; dT=db[TE]; cd=yt["CD"][TE]==1
for n,mk in {"female":dT.sex.values==1,"male":dT.sex.values==0,"age<65":dT.age.values<65,"age>=65":dT.age.values>=65,"conduction disease":cd,"no conduction disease":~cd,"has superclass label":dT.n_super.values>0}.items():
    w=Wn[:,mk]; e=(S.mean(0))[mk]; r=R.mean(0)[mk]; sub[n]={"n":int(mk.sum()),"substitution":float(e.mean()),"ci":ci((w@e)/w.sum(1)),"refit":float(r.mean())}
res["subgroups"]=sub
grp={}
for g in GROUPS: grp[g]=float(np.mean([np.mean((P[("base","lgbm",s,t,c)]["grp:"+g][TE]>=thr(P[("base","lgbm",s,t,c)]["native"][CA],yt[c][CA]))!=per[(s,t,c)][0]) for s,t in pairs2 for c in CLASSES]))
res["group_substitution"]=grp
three=[]
for kind in ("lgbm","logit"):
    for s in X:
        for t in X:
            if s==t: continue
            F=[];A0=[];A1=[];Bs=[]
            for c in CLASSES:
                p=P[("three",kind,s,None,c)]; y=yt[c]; h=thr(p[s][CA],y[CA]); F.append(np.mean((p[s][TE]>=h)!=(p[t][TE]>=h))); A0.append(roc_auc_score(y[TE],p[s][TE])); A1.append(roc_auc_score(y[TE],p[t][TE])); Bs.append(brier_score_loss(y[TE],p[t][TE]))
            three.append(dict(model=kind,source=s,target=t,flip=np.mean(F),auroc_native=np.mean(A0),auroc_sub=np.mean(A1),brier_sub=np.mean(Bs)))
pd.DataFrame(three).to_csv(f"{OUT}/three_algorithms.csv",index=False)
# conventional criteria and agreement, all ECGs
crit={}; n=len(db)
def cr(x):
    q=x.QT_Int_Global/np.sqrt(x.RR_Mean_Global/1000); return {"QRS duration >=120 ms":x.QRS_Dur_Global>=120,"PR interval >200 ms":x.PR_Int_Global>200,"QTc (Bazett) >=460 ms":q>=460,"QTc (Bazett) >=500 ms":q>=500,"Sokolow-Lyon voltage >=3.5 mV":(-x.S_Amp_V1+np.maximum(x.R_Amp_V5,x.R_Amp_V6))>=3.5}
A,B=cr(X["12sl"]),cr(X["unig"]); Wa=np.array(list(cluster_boot(pid,1000,2)))
need={"PR interval >200 ms":["PR_Int_Global"],"QTc (Bazett) >=460 ms":["QT_Int_Global","RR_Mean_Global"],"QTc (Bazett) >=500 ms":["QT_Int_Global","RR_Mean_Global"]}; Wfull=Wa
for k in A:
    ok=np.all([X[z][need[k]].notna().all(axis=1) for z in ("12sl","unig")],0) if k in need else np.ones(n,bool); Wa=Wfull[:,ok]   # both programs reported the measurement
    a,b=A[k].values[ok],B[k].values[ok]; d=(a!=b).astype(float); po=1-d.mean(); pe=a.mean()*b.mean()+(1-a.mean())*(1-b.mean())
    crit[k]={"n":int(ok.sum()),"pos_12sl":float(a.mean()),"pos_unig":float(b.mean()),"discordant":float(d.mean()),"ci":ci(Wa@d/Wa.sum(1)),"of_either_positive":float(d.sum()/(a|b).sum()),"kappa":float((po-pe)/(1-pe))}
res["criteria"]=crit; ag=[]
for g in GLOB:
    for t in ("unig","ecgdeli"):
        d=(X[t][g]-X["12sl"][g]).dropna(); ag.append(dict(feature=g,comparison=f"{t} minus 12sl",n=len(d),bias=d.mean(),sd=d.std(),loa_low=d.mean()-1.96*d.std(),loa_high=d.mean()+1.96*d.std(),median_abs=d.abs().median()))
pd.DataFrame(ag).to_csv(f"{OUT}/agreement.csv",index=False)
res["missing"]={n:{g:float(X[n][g].isna().mean()) for g in GLOB} for n in X}
json.dump(res,open(f"{OUT}/results.json","w"),indent=1); print(json.dumps({k:res[k] for k in res if k not in("variant_means","missing")},indent=0)[:6000]); print(pd.DataFrame(res["variant_means"]["lgbm"]).T.round(4).to_string()); print(pd.DataFrame(res["variant_means"]["logit"]).T.round(3).to_string()); print(pd.DataFrame(three).round(3).to_string()); print(pd.DataFrame(ag).round(1).to_string())
