"""Usage: 07_figures.py RESULTS OUTDIR"""
import sys,json,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
I,O=sys.argv[1:3]; R=json.load(open(f"{I}/results.json")); N=json.load(open(f"{I}/natural.json"))
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","pdf.fonttype":42})
C={"ffill":"#D55E00","gp_online":"#CC79A7","interp":"#0072B2","gp_revised":"#56B4E9","indicators":"#E69F00","retrained":"#009E73","wait":"#222222","submodels":"#777777","last_value":"#999999"}
NM={"ffill":"Forward fill","gp_online":"Online Gaussian process","interp":"Interpolation","gp_revised":"Revised Gaussian process","indicators":"Missingness indicators","retrained":"Retrained with outages","wait":"Wait for full window","last_value":"Last value"}
def save(f,n):
    for e in("pdf","svg","png","tiff"): f.savefig(f"{O}/{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
    plt.close(f)
P=R["primary"]; t=np.arange(24)*5
f,ax=plt.subplots(1,2,figsize=(7.2,3.3),gridspec_kw=dict(wspace=.28))
MK={"ffill":"s","gp_online":"D","interp":"o","indicators":"^","retrained":"v","wait":"x"}
for a in MK:
    c=P["arms"][a]; ax[0].plot(t[:15],c["curve"][:15],color=C[a],marker=MK[a],ms=3.5,lw=1.3,label=NM[a]); ax[0].fill_between(t[:15],c["curve_lo"][:15],c["curve_hi"][:15],color=C[a],alpha=.15,lw=0)
ax[0].axhline(0,color="k",lw=.6); ax[0].set(xlabel="Minutes since reconnection",ylabel="Excess absolute error, mg/dL",title="A. Excess over complete data"); ax[0].legend(frameon=False,fontsize=7)
ref=np.array(P["reference_curve"])
ax[1].plot(t,ref,color="#555",lw=2,label="Complete data"); ax[1].plot(t,P["last_value_curve"],color=C["last_value"],ls="--",label="Last value (no forecast)")
for a in("ffill","interp"): ax[1].plot(t,ref+np.array(P["arms"][a]["curve"]),color=C[a],marker=MK[a],ms=3,lw=1.2,label=NM[a])
ax[1].set(xlabel="Minutes since reconnection",ylabel="Mean absolute error, mg/dL",title="B. Error of the forecast",ylim=(0,None)); ax[1].legend(frameon=False,fontsize=7,loc="lower right"); save(f,"figure1")
f,ax=plt.subplots(figsize=(6.4,3.3)); A=["ffill","gp_online","interp","gp_revised","indicators","retrained","wait"]
for i,a in enumerate(A):
    for j,n in enumerate((15,30,60,120)):
        e=R[f"L12_gb_{n}_30_all"]["arms"][a]["integrated"]; x=j+(i-3)*.11; ax.errorbar(x,e["est"],yerr=[[e["est"]-e["ci"][0]],[e["ci"][1]-e["est"]]],color=C[a],marker=MK.get(a,"P"),ms=4.5,lw=1.1,capsize=0,label=NM[a] if j==0 else None)
ax.axhline(0,color="k",lw=.6); ax.set_xticks(range(4),["15","30","60","120"]); ax.set(xlabel="Length of outage, minutes",ylabel="Excess error over two hours, mg/dL·h"); ax.legend(frameon=False,fontsize=7,loc="center left",bbox_to_anchor=(1.01,.5)); save(f,"figure2")
S=[("Primary: 60-min outage, 30-min forecast","primary"),None]+[(f"{n}-min outage",f"L12_gb_{n}_30_all") for n in(15,30,120)]+[("60-min forecast","L12_gb_60_60_all"),("Ridge model","L12_ridge_60_30_all"),("Ridge, 30-min window","L6_ridge_60_30_all"),("Ridge, 120-min window","L24_ridge_60_30_all"),("Outage during rapid change","L12_gb_60_30_rapid"),("Outage during steady glucose","L12_gb_60_30_steady"),None,("Hall","ds_hall"),("Colás","ds_colas"),("BIG IDEAs","ds_bigideas"),("D1NAMO (type 1 diabetes)","ds_d1namo"),None,("Natural gaps","nat")]
f,ax=plt.subplots(figsize=(6.2,4.4)); y=0; T=[]
for s in S:
    y-=1
    if s is None: y+=.4; continue
    if s[1]=="nat": e=N["gb_all"]["arms"]["interp"]["integrated_minus_wait"]; n=N["gb_all"]["participants"]
    else: e=R[s[1]]["arms"]["interp"]["minus_wait"]; n=R[s[1]]["participants"]
    ax.errorbar(e["est"],y,xerr=[[e["est"]-e["ci"][0]],[e["ci"][1]-e["est"]]],color=C["interp"],marker="D" if s[1]=="primary" else "o",ms=6 if s[1]=="primary" else 4,lw=1.3); T.append((y,f"{s[0]} (n={n})"))
ax.axvline(0,color="k",lw=.8); ax.set_yticks([a for a,_ in T],[b for _,b in T]); ax.set_xlabel("Interpolation minus waiting, mg/dL·h over two hours\n(below zero: interpolation loses less)"); save(f,"figure3")
