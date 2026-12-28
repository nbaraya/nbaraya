"""Figures for P07 from saved results."""
import os, json, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); R=H+"/../05_Results/"; O=H+"/../07_Figures/"; r=json.load(open(R+"results.json"))
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","pdf.fonttype":42})
OR,BL,GR,TE="#D55E00","#0072B2","#8a8a8a","#009E73"
def save(f,n):
    for e in ("pdf","svg","png","tiff"): f.savefig(f"{O}{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
f,ax=plt.subplots(1,2,figsize=(7.2,2.9),sharey=True)
for a,k,t,l in zip(ax,("systematic","heldout"),(f"Systematic faults (n = {r['systematic']['verified']})",f"Realistic faults (n = {r['heldout']['verified']})"),"ab"):
    d=pd.read_csv(R+k+"_curves.csv"); c=d[d.n<=200]
    a.plot(d.n,100*d.A,color=GR,lw=1.6,marker="o",ms=3); a.plot(d[d.n<=2000].n,100*d[d.n<=2000].B,color=BL,lw=1.6,marker="s",ms=3); a.plot(c.n,100*c.C,color=OR,lw=2,marker="D",ms=3.5)
    a.set_xscale("log"); a.set_xlabel("Test patients (log scale)"); a.set_title(l,loc="left",fontweight="bold"); a.text(.5,1.03,t,transform=a.transAxes,ha="center"); a.grid(axis="y",color="#eee",lw=.6); a.set_axisbelow(True); a.set_ylim(0,100); a.set_xticks([1,10,100,1000,10000]); a.set_xticklabels(["1","10","100","1,000","10,000"])
ax[0].set_ylabel("Faults detected, %")
from matplotlib.lines import Line2D
f.legend([Line2D([],[],color=c,marker=m,ms=4) for c,m in((OR,"D"),(BL,"s"),(GR,"o"))],["Constructed boundary patients","Random synthetic, eligible only","Random synthetic"],ncol=3,frameon=False,loc="lower center",bbox_to_anchor=(.5,-.15)); save(f,"figure1")
N={"M1":"Poor glycaemic control","M2":"Blood pressure control","M3":"Statin therapy","M4":"Colorectal screening","M5":"30-day readmission","M6":"Statin adherence"}
f,ax=plt.subplots(1,2,figsize=(7.2,2.7),sharey=True)
for a,k,l,t in zip(ax,("systematic","heldout"),"ab",("Systematic faults","Realistic faults")):
    d=pd.read_csv(R+k+"_by_measure.csv")
    for i,x in d.iterrows():
        a.plot([100*x.A,100*x.C],[i,i],color="#c8c8c8",lw=1.5,zorder=1); a.scatter(100*x.A,i,color=GR,s=28,zorder=2); a.scatter(100*x.Afull,i,facecolor="w",edgecolor=GR,s=28,zorder=2); a.scatter(100*x.C,i,color=OR,s=28,marker="D",zorder=3)
    a.set_yticks(range(6)); a.set_yticklabels([N[m] for m in d.measure]); a.set_xlim(0,103); a.set_xlabel("Faults detected, %"); a.set_title(l,loc="left",fontweight="bold"); a.text(.5,1.03,t,transform=a.transAxes,ha="center"); a.grid(axis="x",color="#eee",lw=.6); a.set_axisbelow(True)
ax[0].invert_yaxis()
f.legend([Line2D([],[],ls="",color=OR,marker="D",ms=5),Line2D([],[],ls="",color=GR,marker="o",ms=5),Line2D([],[],ls="",markerfacecolor="w",color=GR,marker="o",ms=5)],["Constructed patients","Same number of random patients","All 12,109 random patients"],ncol=3,frameon=False,loc="lower center",bbox_to_anchor=(.5,-.17)); save(f,"figure2")
f,ax=plt.subplots(1,2,figsize=(7.2,2.6),sharey=True); T=["0","0.001","0.01","0.05"]
for a,k,l,t in zip(ax,("systematic","heldout"),"ab",("Systematic faults","Realistic faults")):
    y=[100*r[k]["detection"]["Afull"]["est"]]+[100*r[k]["aggregate"]["synthea"][x] for x in T]; a.bar(range(5),y,color=[OR]+[BL]*4,width=.62)
    for i,v in enumerate(y): a.text(i,v+1.5,f"{v:.0f}",ha="center")
    a.set_xticks(range(5)); a.set_xticklabels(["Patient by\npatient","Rate,\nexact","Rate,\n±0.1 pt","Rate,\n±1 pt","Rate,\n±5 pt"]); a.set_title(l,loc="left",fontweight="bold"); a.text(.5,1.03,t,transform=a.transAxes,ha="center"); a.set_ylim(0,100)
ax[0].set_ylabel("Faults detected, %"); save(f,"figure3")
