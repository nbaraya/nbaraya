"""Post hoc checks (labelled post hoc in the paper). Usage: 04_supplementary.py PRED_DIR"""
import sys, pickle, json
exec(open("01_main.py").read().split("pairs2 =")[0]); pairs2=[("12sl","unig"),("unig","12sl")]
P=pickle.load(open(f"{sys.argv[1]}/p01_preds.pkl","rb"))["P"]; r={}; g=lambda p,c:p[TE]>=thr(p[CA],Y[c].values[CA])
W=np.array(list(cluster_boot(pid[TE],2000))); W/=W.sum(1,keepdims=True)
for s,t in pairs2:
    B={c:g(P[("base","lgbm",s,t,c)]["native"],c) for c in CLASSES}
    a=np.array([np.any([g(P[("refit","lgbm",s,b,c)]["native"],c)!=B[c] for c in CLASSES],0) for b in range(20)]).mean(0)
    S=np.any([(P[("base","lgbm",s,t,c)]["sub"][TE]>=thr(P[("base","lgbm",s,t,c)]["native"][CA],Y[c].values[CA]))!=B[c] for c in CLASSES],0).astype(float)
    r[f"any_label_{s}_to_{t}"]=dict(substitution=float(S.mean()),refit=float(a.mean()),excess=float((S-a).mean()),ci=ci(W@(S-a)))
# distance from threshold: flips by native risk band; flips in confident predictions
D_,F_,Q_=[],[],[]
for s,t in pairs2:
    for c in CLASSES:
        p=P[("base","lgbm",s,t,c)]; h=thr(p["native"][CA],Y[c].values[CA]); d=np.abs(p["native"][TE]-h); D_.append(d); F_.append((p["native"][TE]>=h)!=(p["sub"][TE]>=h))
d,f=np.concatenate(D_),np.concatenate(F_); r["flip_by_distance"]={k:dict(share=float(m.mean()),flip=float(f[m].mean()),share_of_flips=float((f&m).sum()/f.sum())) for k,m in {"<0.05":d<.05,"0.05-0.10":(d>=.05)&(d<.1),"0.10-0.20":(d>=.1)&(d<.2),">=0.20":d>=.2}.items()}
A,B=X["12sl"].PR_Int_Global,X["unig"].PR_Int_Global; ok=A.notna()&B.notna()&(B>0); r["pr_zero_or_missing"]={"12sl_missing":float(A.isna().mean()),"unig_missing_or_zero":float((B.isna()|(B<=0)).mean()),"both_measured_n":int(ok.sum()),"unig_gt200_when_12sl_missing":float((B[A.isna()]>200).mean())}
x,y=A[ok]>200,B[ok]>200; r["PR>200 both measured"]=dict(discordant=float((x!=y).mean()),of_either=float((x!=y).sum()/(x|y).sum()),pos_12sl=float(x.mean()),pos_unig=float(y.mean()))
rr=(X["12sl"].RR_Mean_Global-X["unig"].RR_Mean_Global).abs()<=20; q=lambda x:x.QT_Int_Global/np.sqrt(x.RR_Mean_Global/1000)
for k in (460,500): a,b=(q(X["12sl"])>=k)[rr],(q(X["unig"])>=k)[rr]; r[f"QTc>={k} where RR agrees within 20 ms"]=dict(n=int(rr.sum()),discordant=float((a!=b).mean()),of_either=float((a!=b).sum()/(a|b).sum()))
json.dump(r,open(f"{OUT}/supplementary.json","w"),indent=1); print(json.dumps(r,indent=0))
v=[]
for s,t in pairs2:
    for c in CLASSES:
        p=P[("base","lgbm",s,t,c)]; h=thr(p["native"][CA],Y[c].values[CA]); q=P[("both","lgbm",s,t,c)]; hb=thr(np.r_[q["native"][CA],q["sub"][CA]],np.r_[Y[c].values[CA],Y[c].values[CA]])
        v.append(((p["native"][TE]>=h)!=(p["sub"][TE]>=h)).astype(float)-((q["native"][TE]>=hb)!=(q["sub"][TE]>=hb)))
v=np.mean(v,0); r["reduction_when_trained_on_both"]=dict(est=float(v.mean()),ci=ci(W@v)); json.dump(r,open(f"{OUT}/supplementary.json","w"),indent=1); print(r["reduction_when_trained_on_both"])
