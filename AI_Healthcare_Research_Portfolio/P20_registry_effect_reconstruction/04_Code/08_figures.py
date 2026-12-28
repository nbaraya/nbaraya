"""Figures 1 to 3 from saved results. Usage: 08_figures.py RESULTS FIGDIR"""
import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
R,O=sys.argv[1:3]; r=json.load(open(R+"/results.json")); C=pd.read_csv(R+"/comparison.csv"); F=pd.read_csv(R+"/failures.csv")
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","pdf.fonttype":42}); OR,BL,GR,LG,INK="#D55E00","#0072B2","#7a7a7a","#c9c9c9","#222"
def save(f,n):
    for e in("pdf","svg","png","tiff"): f.savefig(f"{O}/{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
N={"several result rows":"Several result rows (times, event types)","both arms have the same or an uninformative type":"Neither arm identifiable as comparator","more than two result groups":"More than two result groups","one result group":"Only one result group","percentage not attainable with the posted denominator":"Percentage impossible with posted denominator","percentage from a survival analysis":"Percentage from a survival analysis","units other than participants":"Denominator not participants"}
F["lab"]=F.detail.map(N).fillna("Other"); g=F.groupby("lab").n.sum(); g=g.sort_values(ascending=False); g=pd.concat([g.drop("Other"),g[["Other"]]]); p=r["primary"]; T=p["n"]
f,a=plt.subplots(figsize=(6.6,3)); y=[p["k"]]+list(g); L=["Effect reconstructed"]+list(g.index); a.barh(range(len(y)),[100*v/T for v in y],color=[BL]+[GR]*len(g),height=.66)
for i,v in enumerate(y): a.text(100*v/T+.7,i,f"{100*v/T:.1f}%  ({v:,})",va="center",color=INK)
a.set_yticks(range(len(y))); a.set_yticklabels(L); a.invert_yaxis(); a.set_xlim(0,70); a.set_xlabel(f"Eligible trials, % (n = {T:,})"); a.tick_params(axis="y",length=0); save(f,"figure1")
G=[("Agrees",["match"],BL,INK),("Agrees, direction reversed",["reversed"],OR,INK),("Close (within 1 point or 5%)",["close","close, reversed"],LG,INK),("Differs",None,GR,INK)]
f,a=plt.subplots(figsize=(6.8,2.3)); rows=[("Crude method named","crude"),("Method not stated","unstated"),("Model or Mantel-Haenszel,\nadjustment not stated","model"),("Adjusted or stratified","adjusted")]
for i,(l,k) in enumerate(rows):
    d=r["agreement"][k]; cl={q:v["k"] for q,v in d["classes"].items()}; x=0; used=0
    for nm,ks,c,t in G:
        v=sum(cl.get(q,0) for q in ks) if ks else d["n"]-used; used+=v; w=100*v/d["n"]; a.barh(i,w,left=x,color=c,edgecolor="w",linewidth=1.5,height=.62)
        if w>4.5: a.text(x+w/2,i,f"{w:.0f}",ha="center",va="center",color="w" if c in(BL,GR,OR) else INK)
        x+=w
a.set_yticks(range(4)); a.set_yticklabels([f"{l} (n = {r['agreement'][k]['n']})" for l,k in rows]); a.invert_yaxis(); a.set_xlim(0,100); a.set_xlabel("Trials, %"); a.tick_params(axis="y",length=0)
f.legend([plt.Rectangle((0,0),1,1,color=c) for _,_,c,_ in G],[x[0] for x in G],ncol=4,frameon=False,loc="lower center",bbox_to_anchor=(.42,-.24),handlelength=1); save(f,"figure2")
f,ax=plt.subplots(1,2,figsize=(6.8,3.2)); C["k"]=np.where(C.cls=="match","m",np.where(C.cls.str.contains("reversed"),"r","o")); S={"m":(BL,"o",.45,14),"o":(GR,"s",.8,14),"r":(OR,"D",1,18)}
d=C[C.measure=="RD"].copy(); d["x"]=100*d.RD; d["y"]=np.where(d.scale==1,100,1)*d.value; e=C[(C.measure!="RD")&(C.value>0)].copy(); e["x"]=np.where(e.measure=="RR",e.RR,e.OR); e["y"]=e.value; e=e[e.x.notna()]
for a,q,t,l in((ax[0],d,f"Risk difference, points (n = {len(d)})","a"),(ax[1],e,f"Relative risk or odds ratio (n = {len(e)})","b")):
    lim=(-100,100) if l=="a" else (.03,200)
    if l=="b": a.set_xscale("log"); a.set_yscale("log")
    a.plot(lim,lim,color="#444",lw=.7,zorder=0); a.plot(lim,lim[::-1] if l=="a" else (1/lim[0],1/lim[1]),color="#444",lw=.7,ls=":",zorder=0); o=0 if l=="a" else 1; a.axhline(o,color="#e2e2e2",lw=.7,zorder=0); a.axvline(o,color="#e2e2e2",lw=.7,zorder=0)
    for k,(c,m,al,s) in S.items(): z=q[q.k==k]; a.scatter(z.x,z.y,color=c,marker=m,alpha=al,s=s,lw=.3,edgecolor="w")
    a.set_xlim(lim); a.set_ylim(lim); a.set_title(l,loc="left",fontweight="bold"); a.text(.5,1.03,t,transform=a.transAxes,ha="center"); a.set_xlabel("Reconstructed, treatment versus comparator"); a.set_aspect("equal")
    if l=="b": a.set_xticks([.1,1,10,100]); a.set_yticks([.1,1,10,100]); a.set_xticklabels(["0.1","1","10","100"]); a.set_yticklabels(["0.1","1","10","100"])
ax[0].set_ylabel("Posted by the sponsor"); f.legend([Line2D([],[],ls="",color=S[k][0],marker=S[k][1],ms=5) for k in "mro"],["Agrees","Direction reversed","Other difference"],ncol=3,frameon=False,loc="lower center",bbox_to_anchor=(.5,-.07)); f.tight_layout(); save(f,"figure3")
print(len(d),len(e),((e.y>200)|(e.x>200)|(e.x<.03)|(e.y<.03)).sum())
