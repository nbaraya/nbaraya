"""Post hoc, prompted by independent verification: P and T waves described by their positive and negative phases in both
programs (so biphasic waves cannot be matched to different phases), and P-dependent intervals blanked in both programs
when either omits them. Same models, folds, threshold rule and 20 refits as the primary analysis."""
import sys; exec(open("01_main.py").read().split("pairs2 =")[0]); pairs2=[("12sl","unig"),("unig","12sl")]
H={}
for n in ("12sl","unig"):
    x=X[n].copy(); cols=[f"{w}p_Amp_{l}" for w in "PT" for l in LEADS]; e=pd.read_csv(f"{D}/ptbxlplus/{n}_features.csv",usecols=["ecg_id"]+cols).set_index("ecg_id").loc[x.index]
    if n=="12sl": e[[c for c in cols if c[0]=="T"]]/=1000      # released in microvolts
    for w in "PT":
        for l in LEADS:
            a,b=x[f"{w}_Amp_{l}"].values,e[f"{w}p_Amp_{l}"].values; x[f"{w}pos_{l}"]=np.fmax(np.fmax(a,b),0); x[f"{w}neg_{l}"]=np.fmin(np.fmin(a,b),0)
    H[n]=x
C=[c for c in FEAT2 if c[:5] not in ("P_Amp","T_Amp")]+[f"{w}{s}_{l}" for w in "PT" for s in ("pos","neg") for l in LEADS]
PD=["PR_Int_Global","P_Dur_Global","P_AxisFront_Global_sin","P_AxisFront_Global_cos"]; gone=H["12sl"].PR_Int_Global.isna()|H["unig"].PR_Int_Global.isna()
for n in H: H[n].loc[gone,PD]=np.nan
X=H; V={n:H[n][C].values for n in H}; jobs=[]; keys=[]
for s,t in pairs2:
    for c in CLASSES:
        jobs.append(delayed(fitp)("lgbm",C,s,c,{"n":V[s],"s":V[t]})); keys.append((s,c,-1))
        for b in range(20): jobs.append(delayed(fitp)("lgbm",C,s,c,{"n":V[s]},boot=b)); keys.append((s,c,b))
P=dict(zip(keys,Parallel(n_jobs=int(sys.argv[1]),prefer="threads")(jobs))); S=[];R=[];A=[]
for s,t in pairs2:
    for c in CLASSES:
        y=Y[c].values; p=P[s,c,-1]; h=thr(p["n"][CA],y[CA]); a=p["n"][TE]>=h; S.append(a!=(p["s"][TE]>=h)); A.append((roc_auc_score(y[TE],p["n"][TE]),roc_auc_score(y[TE],p["s"][TE])))
        R.append(np.mean([(P[s,c,b]["n"][TE]>=thr(P[s,c,b]["n"][CA],y[CA]))!=a for b in range(20)],0))
S=np.mean(np.array(S,float),0); R=np.mean(R,0); W=np.array(list(cluster_boot(pid[TE],2000))); W/=W.sum(1,keepdims=True); k=lambda v:dict(est=float(v.mean()),ci=ci(W@v))
r=dict(substitution=k(S),refit=k(R),excess=k(S-R),auroc_native=float(np.mean(A,0)[0]),auroc_sub=float(np.mean(A,0)[1])); json.dump(r,open(f"{OUT}/harmonised.json","w"),indent=1); print(json.dumps(r))
