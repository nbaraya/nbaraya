"""P01 figures, built only from files in 05_Results."""
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R=json.load(open("../05_Results/results.json")); T=pd.read_csv("../05_Results/variants.csv"); A3=pd.read_csv("../05_Results/three_algorithms.csv")
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.7,"pdf.fonttype":42,"legend.frameon":False})
BL,OR,GR="#0072B2","#D55E00","#8a8a8a"; LB={"NORM":"Normal ECG","MI":"Myocardial infarction","STTC":"ST/T change","CD":"Conduction disturbance","HYP":"Hypertrophy"}
def save(f,n):
    for e in ("pdf","svg","png","tiff"): f.savefig(f"../07_Figures/{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
    plt.close(f)
# Figure 1: discrimination barely moves, decisions do
L=T[(T.model=="lgbm")]; f,ax=plt.subplots(1,2,figsize=(7.2,3.1),gridspec_kw=dict(wspace=.16)); y=0; tick=[]
for c in LB:
    for (s,t),m in zip((("12sl","unig"),("unig","12sl")),("o","s")):
        q=L[(L.label==c)&(L.source==s)].set_index("variant"); ax[0].plot([q.auroc["native"],q.auroc["substituted"]],[y,y],color="#c8c8c8",lw=1.5,zorder=1)
        ax[0].scatter(q.auroc["native"],y,marker=m,color=GR,s=24,zorder=2); ax[0].scatter(q.auroc["substituted"],y,marker=m,color=OR,s=24,zorder=3)
        k=[x for x in R["per_label"] if x["label"]==c and x["source"]==s][0]
        ax[1].plot(100*np.array(k["refit_range"]),[y,y],color=GR,lw=1.5); ax[1].scatter(100*k["refit"],y,marker=m,color=GR,s=24); ax[1].plot(100*np.array(k["ci"]),[y,y],color=OR,lw=1.5); ax[1].scatter(100*k["substitution"],y,marker=m,color=OR,s=24); y+=1
    tick.append(y-1.5); y+=.7
for a in ax: a.invert_yaxis(); a.set_yticks(tick); a.grid(axis="x",color="#eee",lw=.6); a.set_axisbelow(True)
ax[0].set_yticklabels(LB.values()); ax[1].set_yticklabels([]); ax[0].set_xlabel("AUROC, test ECGs"); ax[1].set_xlabel("Decisions changed, % of ECGs"); ax[1].set_xlim(0)
h=[plt.Line2D([],[],marker="o",ls="",color=GR),plt.Line2D([],[],marker="o",ls="",color=OR),plt.Line2D([],[],marker="o",ls="",color="k",mfc="w"),plt.Line2D([],[],marker="s",ls="",color="k",mfc="w")]
f.legend(h,["Original software (left); model refitted (right)","Software replaced","Trained on 12SL","Trained on Uni-G"],ncol=2,loc="lower center",bbox_to_anchor=(.5,-.17)); ax[0].set_title("a",loc="left",fontweight="bold"); ax[1].set_title("b",loc="left",fontweight="bold"); save(f,"figure1")
# Figure 2: remedies
M=R["variant_means"]["lgbm"]; V=[("substituted","No action"),("threshold re-derived","New threshold"),("score recalibrated","Recalibrated score"),("quantile mapped","Quantile-mapped features"),("paired linear map","Paired linear mapping"),("both, target input","Trained on both programs")]
f,ax=plt.subplots(1,2,figsize=(7.2,2.6),gridspec_kw=dict(wspace=.12)); yy=np.arange(len(V))
ax[0].barh(yy,[100*M[k]["flip"] for k,_ in V],color=[OR]+[BL]*5,height=.6); ax[0].axvline(100*R["primary"]["refit"]["est"],color="k",lw=1,ls="--"); ax[0].set_yticks(yy); ax[0].set_yticklabels([v for _,v in V]); ax[0].invert_yaxis(); ax[0].set_xlabel("Decisions changed, % of ECGs")
for i,(k,_) in enumerate(V): ax[0].text(100*M[k]["flip"]+.08,i,f"{100*M[k]['flip']:.1f}",va="center",fontsize=8)
ax[0].text(100*R["primary"]["refit"]["est"],-.72,"refit alone",ha="center",fontsize=7.5)
ax[1].scatter([M[k]["auroc"] for k,_ in V],yy,color=[OR]+[BL]*5,s=28); ax[1].axvline(M["native"]["auroc"],color="k",lw=1,ls="--"); ax[1].set_yticks(yy); ax[1].set_yticklabels([]); ax[1].invert_yaxis(); ax[1].set_xlim(.90,.93); ax[1].set_xticks([.90,.91,.92,.93]); ax[1].set_xlabel("Mean AUROC"); ax[1].text(M["native"]["auroc"],-.72,"original software",ha="center",fontsize=7.5); ax[1].grid(axis="x",color="#eee",lw=.6); ax[1].set_axisbelow(True)
for a,l in zip(ax,"ab"): a.set_title(l,loc="left",fontweight="bold",pad=12)
save(f,"figure2")
# Figure 3: three-algorithm matrix
N=["12sl","unig","ecgdeli"]; P=["12SL","Uni-G","ECGDeli"]; f,ax=plt.subplots(1,2,figsize=(6.4,2.8),gridspec_kw=dict(wspace=.45))
q=A3[A3.model=="lgbm"]; F=np.full((3,3),np.nan); U=np.full((3,3),np.nan)
for r in q.itertuples(): i,j=N.index(r.source),N.index(r.target); F[i,j]=100*r.flip; U[i,j]=r.auroc_sub; U[i,i]=r.auroc_native
for a,Z,cm,fm,l in ((ax[0],F,"Oranges","{:.1f}%","a"),(ax[1],U,"Blues","{:.3f}","b")):
    a.imshow(Z,cmap=cm,vmin=0 if l=="a" else .5,vmax=np.nanmax(Z)*1.05)
    for i in range(3):
        for j in range(3): a.text(j,i,"–" if np.isnan(Z[i,j]) else fm.format(Z[i,j]),ha="center",va="center",color="w" if (not np.isnan(Z[i,j]) and (Z[i,j]-(0 if l=="a" else .5))/(np.nanmax(Z)*1.05-(0 if l=="a" else .5))>.6) else "k")
    a.set_xticks(range(3)); a.set_xticklabels(P); a.set_yticks(range(3)); a.set_yticklabels(P); a.set_xlabel("Software at deployment"); a.set_ylabel("Software at training"); a.set_title(l,loc="left",fontweight="bold"); [s.set_visible(False) for s in a.spines.values()]; a.tick_params(length=0)
save(f,"figure3")
