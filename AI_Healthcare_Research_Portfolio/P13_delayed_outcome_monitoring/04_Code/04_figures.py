"""usage: 04_figures.py TMP"""
import sys,os,json,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import simlib as S
TMP=sys.argv[1]; R=json.load(open(f"{H}/../05_Results/results.json")); M=R["main"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.6,"pdf.fonttype":42})
ST=["oracle","complete","maturity","adjusted"]; LB={"oracle":"Oracle (no delay)","complete":"Complete-case","maturity":"Maturity window","adjusted":"Delay-adjusted"}
C={"oracle":"#555555","complete":"#E69F00","maturity":"#0072B2","adjusted":"#009E73"}; MK={"oracle":"D","complete":"s","maturity":"o","adjusted":"^"}
def save(f,n):
    for e in("pdf","svg","png","tiff"): f.savefig(f"{H}/../07_Figures/{n}.{e}",dpi=300,bbox_inches="tight",**({"pil_kwargs":{"compression":"tiff_lzw"}} if e=="tiff" else {}))
    plt.close(f)
# 1 decomposition
f,ax=plt.subplots(1,3,figsize=(7,2.5),sharey=True,sharex=True)
for a,v in zip(ax,(10,30,100)):
    e=M[f"diabetes|0|{v}|event_first|step15"]; ev=e["oracle_cusum"]["rmdt"]
    for i,s in enumerate(("adjusted","complete","maturity")):
        d=e[s+"_cusum"]; lc=d["label_cost"]; a.barh(i,ev,color="#BBBBBB",height=.62); a.barh(i,lc,left=ev+.5,color=C[s],height=.62)
        a.errorbar(d["rmdt"],i,xerr=[[d["rmdt"]-d["rmdt_ci"][0]],[d["rmdt_ci"][1]-d["rmdt"]]],color="k",lw=.8,capsize=2)
        a.text(d["rmdt_ci"][1]+3,i,f"{d['rmdt']:.0f}",va="center"); a.text(ev+lc/2,i,f"{lc:.0f}",va="center",ha="center",color="k" if s=="complete" else "w",fontweight="bold",fontsize=7); a.text(ev/2,i,f"{ev:.0f}",va="center",ha="center",fontsize=7)
    a.set_yticks(range(3)); a.set_yticklabels(["Delay-adjusted","Complete-case","Maturity window"]); a.tick_params(axis="y",length=0)
    a.set_xlabel("Mean days to detection"); a.set_xlim(0,122); a.set_xticks([0,50,100]); a.text(0,1.04,f"{'ABC'[(10,30,100).index(v)]}  {v} patients per day",transform=a.transAxes,fontweight="bold")
save(f,"figure1_decomposition")
# 2 benign changes
PH=json.load(open(f"{H}/../05_Results/posthoc_long_window.json"))
SC=[("none","No change (check)"),("casemix","Case mix: sicker"),("vol_up","Volume ×1.5"),("vol_down","Volume ×0.67"),("faster","Labels faster (lag 5→1 d)"),("slower","Labels slower (lag 5→15 d)"),("asc_up","Events captured 90→100%"),("asc_down","Events captured 90→75%")]
f,ax=plt.subplots(1,2,figsize=(7,3.9),sharey=True)
for a,ch,t in zip(ax,("cusum","oe"),("A  CUSUM","B  Rolling 60-day O:E")):
    for i,(s,l) in enumerate(SC):
        e=(R["check"] if s=="none" else M)[f"diabetes|0|30|event_first|{s}"]
        if i%2==0: a.axhspan(i-.5,i+.5,color="#F4F4F4",zorder=0,lw=0)
        for j,k in enumerate(ST):
            d=e[f"{k}_{ch}"]; y=i+(j-2)*.17; q=100*d["p365"]; a.plot([100*x for x in d["p365_ci"]],[y,y],color=C[k],lw=1); a.plot(q,y,MK[k],color=C[k],ms=4,label=LB[k] if i==0 else None,clip_on=False)
        if s in PH:
            d=PH[s][f"maturity75_{ch}"]; y=i+2.5*.17; a.plot([100*x for x in d["p365_ci"]],[y,y],color=C["maturity"],lw=1); a.plot(100*d["p365"],y,"o",color=C["maturity"],mfc="w",ms=4,label="Maturity window, 75 d (post hoc)" if i==0 else None,clip_on=False)
    a.axvline(10,color="k",lw=.7,ls="--"); a.axvline(20,color="k",lw=.7,ls=":"); a.set_xlim(0,100); a.tick_params(axis="y",length=0); a.set_xlabel("False-alarm probability within 365 days, %"); a.text(0,1.02,t,transform=a.transAxes,fontweight="bold")
ax[0].set_yticks(range(len(SC))); ax[0].set_yticklabels([l for _,l in SC]); ax[0].set_ylim(len(SC)-.5,-.5); ax[0].tick_params(axis="y",length=0)
f.legend(*ax[0].get_legend_handles_labels(),loc="lower center",ncol=5,frameon=False,bbox_to_anchor=(.5,-.05),fontsize=7,columnspacing=1,handletextpad=.2); f.tight_layout(); save(f,"figure2_benign_changes")
# 3 masking: cumulative detection
f,ax=plt.subplots(1,4,figsize=(7.2,2.3),sharey=True); base="diabetes-0-30-event_first-"; mx=np.load(f"{TMP}/sim/{base}none-cal.npy")[:,:,-1]; h=np.quantile(mx,.9,axis=0)
for n,(a,(s,t)) in enumerate(zip(ax,(("step15","Deterioration only"),("step15+vol_down","+ volume ×0.67"),("step15+slower","+ slower labels"),("step15+asc_down","+ missed events")))):
    x=np.load(f"{TMP}/sim/{base}{s}-alt.npy",mmap_mode="r")
    for k,ls in zip(ST,("-","--","-","-.")):
        m=S.MON.index(k+"_cusum"); a.plot(np.arange(1,181),100*(x[:,m,:180]>h[m]).mean(0),color=C[k],ls=ls,lw=1.4,label=LB[k])
    a.set_xlabel("Days since change"); a.set_xticks([0,60,120,180]); a.text(0,1.05,f"{'ABCD'[n]}  {t}",transform=a.transAxes,fontweight="bold",fontsize=7.5,va="bottom")
ax[0].set_ylabel("Streams alarmed, %"); f.legend(*ax[0].get_legend_handles_labels(),loc="lower center",ncol=4,frameon=False,bbox_to_anchor=(.5,-.13)); f.tight_layout(); save(f,"figure3_masking")
