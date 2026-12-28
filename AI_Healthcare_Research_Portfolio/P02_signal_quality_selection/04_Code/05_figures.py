"""Figures from saved results only."""
import os, json, pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); R=H+"/../05_Results/"; O=H+"/../07_Figures/"; r=json.load(open(R+"results.json"))
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","pdf.fonttype":42})
OR,BL,GR,TE="#D55E00","#0072B2","#8a8a8a","#009E73"
def save(f,n):
    for e in ("pdf","svg","png","tiff"): f.savefig(f"{O}{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
head=lambda a,l,t:(a.set_title(l,loc="left",fontweight="bold"),a.text(.5,1.03,t,transform=a.transAxes,ha="center"))
c=pd.read_csv(R+"curves.csv"); f,ax=plt.subplots(1,2,figsize=(7.2,3),sharey=True)
for a,e,l,t in zip(ax,("sub","beat"),"ab",("Motion-subtracted spectral peak (primary)","Beat detection")):
    d=c[(c.dataset=="dalia")&(c["index"]=="template")&(c.estimator==e)]; x=100*d.keep
    a.plot(x,d.mae,color=GR,ls="--",marker="^",ms=3.5,label="Usual report: error per retained window"); a.plot(x,d.absM,color=BL,marker="s",ms=3.5,label="Measurement error of the mean"); a.plot(x,d.absS,color=OR,marker="D",ms=3.5,label="Selection error of the mean"); a.plot(x,d.absT,color="k",lw=2,marker="o",ms=3.5,label="Total error of the session mean")
    a.set_xlim(103,17); a.set_ylim(0,16.5); a.set_xlabel("Windows retained, %"); head(a,l,t); a.grid(axis="y",color="#eee",lw=.6); a.set_axisbelow(True)
ax[0].set_ylabel("Absolute error, bpm\n(mean over 15 people)"); h,l=ax[0].get_legend_handles_labels(); f.legend(h,l,ncol=2,frameon=False,loc="lower center",bbox_to_anchor=(.5,-.2)); save(f,"figure1")
p=pd.read_csv(R+"participants.csv"); p["con"]=p["T"].abs()-p.rT; f,ax=plt.subplots(2,2,figsize=(7.2,4.4),gridspec_kw=dict(height_ratios=[15,8],hspace=.35,wspace=.12),sharex="col")
for i,(ds,n) in enumerate((("dalia","Daily activity"),("wrist","Exercise"))):
    q=p[p.dataset==ds].sort_values("S").reset_index(drop=True); s=r[ds]["primary"]
    for a,v,k,col in ((ax[i,0],"S","S",OR),(ax[i,1],"con","primary","k")):
        a.axvline(0,color="#bbb",lw=.8); a.scatter(q[v],q.index,color=col,s=16,zorder=3); a.hlines(q.index,0,q[v],color=col,lw=1,alpha=.4); m=s[k]; y=len(q)+.6
        a.plot(m["ci"],[y,y],color=TE,lw=2.4,solid_capstyle="butt"); a.scatter(m["mean"],y,color=TE,marker="D",s=26,zorder=3); a.set_yticks(list(q.index)+[y]); a.set_yticklabels(([x[1:] for x in q.person] if a is ax[i,0] else [""]*len(q))+(["Mean, 95% CI"] if a is ax[i,0] else [""])); a.set_ylim(-.8,y+.8); a.tick_params(axis="y",length=0)
    ax[i,0].set_ylabel(f"{n}: participant")
head(ax[0,0],"a","Selection error, bpm"); head(ax[0,1],"b","Absolute total error, filtering minus\nrandom deletion, bpm"); ax[1,0].set_xlabel("Retained minus full session, ECG only"); ax[1,1].set_xlabel("← filtering better      random deletion better →"); save(f,"figure2")
f,ax=plt.subplots(1,2,figsize=(7.2,3),gridspec_kw=dict(width_ratios=[1.25,1],wspace=.32)); A=r["dalia"]["activity"]["template"]; a=ax[0]
OFF={"sitting":(6,0),"working":(6,0),"driving":(6,2),"lunch":(-6,-5),"transition":(6,0),"table_soccer":(-6,0),"walking":(6,0),"stairs":(6,0),"cycling":(-6,4)}
for k,v in A.items():
    a.errorbar(v["ecg"],100*v["kept"]["mean"],yerr=[[100*(v["kept"]["mean"]-v["kept"]["ci"][0])],[100*(v["kept"]["ci"][1]-v["kept"]["mean"])]],color=OR,marker="o",ms=4,lw=1); o=OFF[k]; a.annotate(k.replace("_"," "),(v["ecg"],100*v["kept"]["mean"]),xytext=o,textcoords="offset points",ha="left" if o[0]>0 else "right",va="center",fontsize=7.5)
a.axhline(50,color="#bbb",lw=.8,ls="--"); a.set_ylim(0,100); a.set_xlim(55,130); a.set_xlabel("Mean ECG heart rate during activity, bpm"); a.set_ylabel("Windows retained, %"); head(a,"a","Retention by activity")
q=p[p.dataset=="dalia"]; a=ax[1]; V=q[["S","S_activity","S_accel"]].values
for v in V: a.plot(range(3),v,color="#c8c8c8",lw=.8,zorder=1)
for j,(k,col) in enumerate((("S",OR),("S_activity",BL),("S_accel",BL))):
    a.scatter([j]*len(q),V[:,j],color=col,s=12,zorder=2); a.plot([j-.2,j+.2],[V[:,j].mean()]*2,color="k",lw=2,zorder=3)
a.axhline(0,color="#bbb",lw=.8); a.set_xticks(range(3)); a.set_xticklabels(["Filtered","Weighted by\nactivity","Weighted by\nacceleration"]); a.set_xlim(-.4,2.4); a.set_ylabel("Selection error, bpm"); head(a,"b","Remedy"); save(f,"figure3")
