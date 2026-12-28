"""Renders 09_Manuscript/manuscript.md. Every result is pulled from 05_Results at render time."""
import os,json,re,csv,subprocess
H=os.path.dirname(os.path.abspath(__file__)); J=lambda q: json.load(open(f"{H}/../{q}"))
FILES={k:J(f"05_Results/{k}.json") for k in("results","posthoc_long_window","posthoc_lag_dose","posthoc_learned_delay")}
R=FILES["results"]; LD=FILES["posthoc_learned_delay"]; REF={r["key"]:r for r in J("01_Literature/references.json")}; AUD=[]
def V(f,path,d=1,m=1):
    """a number taken from FILES[f] at path; every use is recorded for NUMERICAL_AUDIT.csv"""
    x=FILES[f]
    for k in path.split("/"): x=x[int(k)] if isinstance(x,list) else x[k]
    t=f"{m*x:,.0f}" if d=="i" else f"{m*x:.{d}f}".replace("-","−"); AUD.append((f,path,m,x,t)); return f"⟦{len(AUD)-1}⟧"
def W(t,why,raw): AUD.append(("derived",why,1,raw,t)); return f"⟦{len(AUD)-1}⟧"
def X(s,ds="diabetes",v=30,pr="event_first"): return ("check/" if s=="none" else "main/")+f"{ds}|0|{v}|{pr}|{s}/"
def CI(f,p,d=1,m=1): lo,hi=(0,1) if m>0 else (1,0); return f"{V(f,p+'/'+str(lo),d,m)} to {V(f,p+'/'+str(hi),d,m)}"
def D(s,m,ci=False,**k): p=X(s,**k)+m; return V("results",p+"/rmdt")+(f" (95% CI {CI('results',p+'/rmdt_ci')})" if ci else "")
def F(s,m,ci=False,pct="%",**k): p=X(s,**k)+m; return V("results",p+"/p365",1,100)+pct+(f" (95% CI {CI('results',p+'/p365_ci',1,100)})" if ci else "")
def L(s,m,**k): return V("results",X(s,**k)+m+"/label_cost")
def K(c,s="step15",neg=False,inner=False,**k):
    p=X(s,**k)+"contrasts/"+c; g=-1 if neg else 1; x=f"95% CI {CI('results',p+'/ci',1,g)}"; return V("results",p+"/estimate",1,g)+" days"+(f", {x}" if inner else f" ({x})")
def PF(s,m="maturity75_cusum",pct="%"): return V("posthoc_long_window",f"{s}/{m}/p365",1,100)+pct
def PD(s,m="maturity75_cusum"): return V("posthoc_long_window",f"{s}/{m}/rmdt")
prim=f"{V('results','primary/estimate')} days (95% CI {CI('results','primary/ci')})"
def MD(ds,k,d=2,m=1): return V("results",f"models/0/{ds}/{k}",d,m)
def cap(l,k): return V("posthoc_lag_dose",f"captured_by_day_43_among_arriving/{l}/{k}",0,100)+"%"
def dose(l,m): return V("posthoc_lag_dose",f"p365/{l}/{m}",1,100)+"%"
def sh(v): e=R["main"][f"diabetes|0|{v}|event_first|step15"]["adjusted_cusum"]; r=100*e["label_cost"]/e["rmdt"]; return W(f"{r:.0f}",f"label_cost/rmdt, adjusted_cusum, {v}/day",r)+"%"
def rg(ds): a=R["splits"][ds]; return " to ".join(V("results",f"splits/{ds}/{a.index(g(a))}") for g in(min,max))
def LF(s,m="learned_cusum",ci=False): p=f"{s}/{m}"; return V("posthoc_learned_delay",p+"/p365",1,100)+"%"+(f" (95% CI {CI('posthoc_learned_delay',p+'/p365_ci',1,100)})" if ci else "")
def LR(s,m="learned_cusum"): return V("posthoc_learned_delay",f"{s}/{m}/rmdt")
def LC(s,m="learned_minus_known_cusum",neg=False): p=f"{s}/{m}"; g=-1 if neg else 1; return f"{V('posthoc_learned_delay',p+'/estimate',1,g)} days (95% CI {CI('posthoc_learned_delay',p+'/ci',1,g)})"
def LB(s,d,m="learned_cusum"): return V("posthoc_learned_delay",f"{s}/{m}/alarmed_by_day/{d}",1,100)+"%"
def LE(k): return V("posthoc_learned_delay","nonevent_share_arrived_by_day43/"+k,0,100)+"%"
def row(lbl,s,ch,**k): return f"| {lbl} | "+" | ".join(D(s,f"{x}_{ch}",**k) for x in("oracle","complete","maturity","adjusted"))+f" | {K(f'maturity-adjusted_{ch}',s,**k).replace(' days','').replace('95% CI ','')} |"
T2="\n".join(["| Setting | Oracle | Complete-case | Maturity window | Delay-adjusted | Maturity minus adjusted (95% CI) |","|--------------------|----------|----------|----------|----------|----------|",
 "| **CUSUM** | | | | | |",row("Readmission, 10/day","step15","cusum",v=10),row("**Readmission, 30/day (primary)**","step15","cusum"),row("Readmission, 100/day","step15","cusum",v=100),
 row("Same delay for both outcomes","step15","cusum",pr="same_delay"),row("Events reported late","step15","cusum",pr="event_late"),row("Odds ratio 1.25","step125","cusum"),row("Odds ratio 2.0","step20","cusum"),row("Gradual rise over 120 days","gradual","cusum"),row("Prevalence shift","prevalence","cusum"),
 row("ICU mortality, 10/day","step15","cusum",ds="icu",v=10),row("ICU mortality, 30/day","step15","cusum",ds="icu",v=30),"| **Rolling 60-day O:E** | | | | | |",row("Readmission, 30/day","step15","oe"),row("Events reported late","step15","oe",pr="event_late"),row("ICU mortality, 10/day","step15","oe",ds="icu",v=10)])
def r3(lbl,s): return f"| {lbl} | "+" | ".join(F(s,f"{x}_cusum",pct="") for x in("oracle","complete","maturity","adjusted"))+f" | {PF(s,pct='') if s in FILES['posthoc_long_window'] else 'not run'} | "+" | ".join(F(s,f"{x}_oe",pct="") for x in("complete","maturity","adjusted"))+" |"
T3="\n".join(["| Change, no deterioration | Oracle | Complete-case | Maturity 43 d | Delay-adjusted | Maturity 75 d (post hoc) | O:E complete-case | O:E maturity 43 d | O:E delay-adjusted |","|----------------------------|----------|----------|----------|----------|----------|----------|----------|----------|"]+[r3(*x) for x in(("None (independent check)","none"),("Sicker case mix","casemix"),("Volume ×1.5","vol_up"),("Volume ×0.67","vol_down"),("Labels faster, lag 5→1 d","faster"),("Labels slower, lag 5→15 d","slower"),("Event capture 90→100%","asc_up"),("Event capture 90→75%","asc_down"))])
T1="\n".join(["| | Readmission within 30 days | In-hospital death, ICU |","|--------------------|----------|----------|"]+[f"| {l} | {f('diabetes')} | {f('icu')} |" for l,f in (("Source records",lambda q:MD(q,"rows","i")),("Eligible patients",lambda q:MD(q,"eligible","i")),("Training / calibration",lambda q:MD(q,"train","i")+" / "+MD(q,"calib","i")),("Held-out pool (events)",lambda q:MD(q,"pool","i")+" ("+MD(q,"pool_events","i")+")"),("Event rate, %",lambda q:MD(q,"event_rate",1,100)),("AUROC",lambda q:MD(q,"auroc")),("Observed:expected",lambda q:MD(q,"OE")),("Calibration slope",lambda q:MD(q,"cal_slope")))])
LT="\n".join(["| Setting | CUSUM, known delay | CUSUM, learned delay | O:E, known delay | O:E, learned delay |","|--------------------|----------|----------|----------|----------|"]+[f"| {l} | "+" | ".join(LF(k,m)[:-1] for m in("known_cusum","learned_cusum","known_oe","learned_oe"))+" |" for l,k in (("No change","none"),("Labels slower, lag 5→15 d","slower"),("Labels faster, lag 5→1 d","faster"),("Volume ×1.5","vol_up"),("Volume ×0.67","vol_down"),("Event capture 90→100%","asc_up"),("Event capture 90→75%","asc_down"))]+["| *Mean days to detection* | | | | |"]+[f"| {l} | "+" | ".join(LR(k,m) for m in("known_cusum","learned_cusum","known_oe","learned_oe"))+" |" for l,k in (("Odds ratio 1.5","step15"),("Odds ratio 1.5 with slower labels","step15+slower"))])
T=f"""# How long can a clinical risk model deteriorate unnoticed when outcomes arrive late? A simulation study of delayed and incomplete labels

**Naman Baraya**
Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA
Correspondence: [AUTHOR TO CONFIRM]

**Alternative titles:** (1) Monitoring clinical AI when outcomes arrive late: what speed costs in robustness. (2) Alarm limits for clinical AI depend on how outcomes are recorded.

**Keywords:** clinical prediction models; model monitoring; calibration drift; reporting delay; statistical process control; simulation

## Abstract

**Background.** Hospitals check deployed risk models against outcomes, but outcomes arrive late and some never arrive. Using partial follow-up detects deterioration sooner than waiting. What this costs when hospital operations change is unclear.

**Methods.** We trained readmission ({MD('diabetes','eligible','i')} patients) and intensive care mortality ({MD('icu','eligible','i')} patients) models on public data and resampled held-out patients into simulated streams. All dates, delays, missing labels and deterioration were simulated. Cumulative sum (CUSUM) charts used labels received so far (complete-case), a 43-day maturity window, or a delay-adjusted likelihood. Limits gave 10% yearly false-alarm probability under stable operation. The primary outcome was mean time to detect a 1.5-fold rise in outcome odds.

**Results.** At 30 patients per day, detection took {D('step15','maturity_cusum')} days with the maturity window and {D('step15','adjusted_cusum')} with delay adjustment (difference {V('results','primary/estimate')}, 95% CI {CI('results','primary/ci')}), against {D('step15','oracle_cusum')} with instant labels. Higher volume shortened evidence accumulation but not the wait for labels. Without deterioration, slower labels caused false alarms in {V('results',X('slower')+'maturity_cusum/p365',0,100)}% of maturity-window and {F('slower','adjusted_cusum')} of delay-adjusted streams, higher volume in {F('vol_up','complete_cusum')} of complete-case streams, and better event capture in {F('asc_up','complete_cusum')} to {F('asc_up','maturity_cusum')} across all three. In post hoc analyses, learning the delay from recorded dates did not prevent false alarms under slower labels ({LF('slower')}); a 75-day window did ({PF('slower')}), but detection took {PD('step15')} days.

**Conclusions.** In these simulations, false-alarm rates matched under stable reporting diverged when reporting changed. Reporting speed and completeness should be monitored alongside the model.

## Introduction

A hospital that deploys a risk model needs to know when the model stops being right. Calibration, the agreement between predicted and observed risk, can worsen over years even when a model still ranks patients well [@davis2017]. Continual monitoring is therefore widely recommended [@feng2022], although a recent review found that the design of monitoring systems is seldom justified by how well they perform [@feng2025].

Most methods for detecting calibration drift start when the outcome is known [@davis2020; @franck2025]. In practice there is a gap. A readmission is recorded on the day the patient returns, but the absence of a readmission is only certain after 30 days. A death outside hospital may appear months later, through a registry, or never. During this gap a team has three options: analyse the labels it has, wait until nearly all labels are in, or model the delay.

Parts of this problem are solved. Risk-adjusted cumulative sum (CUSUM) charts are established for surgical and hospital outcomes [@steiner2000; @rasmussen2018]. Time-to-event versions use partial follow-up [@biswas2008; @gandy2010]. Steiner and Jones compared charts with the same false-alarm behaviour in a cardiac surgery example: charts that updated continuously signalled a doubling of the odds of death after a median of 56 to 62 days, against 77 days for a chart that waited 30 days for each patient [@steinerjones2010]. Outbreak surveillance has similar corrections for reporting delay [@noufaily2016; @salmon2015], and online advertising has models for delayed conversions [@chapelle2014]. Recent preprints show that immature labels can be mistaken for drift [@yin2026], that delay corrections can mislead comparisons of two models [@dong2026], that delayed labels bias stream metrics [@prati2026], and that monitoring without labels cannot see a change confined to the outcome [@solozobov2026].

These comparisons mostly set and test the alarm limit under one stable reporting process. Hospitals are not stable. Admissions rise, a coding backlog develops, or a new data feed captures events that used to be missed. None of these means the model has deteriorated, but each changes which labels have arrived.

We asked three questions. How long does deterioration go undetected under each strategy when false alarms are matched? How much of that time is spent waiting for labels, rather than accumulating evidence? And what happens to each strategy when hospital operations change and the model does not?

## Methods

### Design

This is a simulation study built on real patients and real model predictions, reported with reference to published guidance for simulation studies [@morris2019]. The scenarios, primary outcome and primary contrast were fixed in a version-controlled internal protocol before any stream was simulated. The protocol was not publicly registered. Later additions are listed in it with dates: three post hoc analyses, identified below, and a note that one planned misspecified chart is algebraically identical to a chart already included.

### Patients and models

For readmission we used the first recorded encounter of each patient in the Diabetes 130-US hospitals dataset [@strack2014], excluding discharges to hospice and deaths. The outcome was readmission within 30 days. For intensive care mortality we used sets a and b of the PhysioNet/Computing in Cardiology Challenge 2012, distributed by PhysioNet [@goldberger2000], with predictors from the first 48 hours. Gradient-boosted trees with fixed settings were trained and then recalibrated on separate patients (Table 1). The remaining patients formed the held-out pool. The models were then frozen.

### Simulated streams

Neither dataset contains usable calendar dates, and record numbers are not chronological. We therefore built artificial streams. Each day a Poisson number of patients was drawn with replacement from the held-out pool, with their real prediction and real outcome. The main setting was 30 patients per day for readmission. After 150 days of stable operation, a change was introduced and alarms were read for 365 days. The stream, not the patient, is the independent unit.

**Label delay.** In the main setting an event was recorded 1 to 30 days after prediction plus an administrative lag (mean 5 days, SD 4), and a non-event 30 days after prediction plus the same type of lag. Ten percent of events and 5% of non-events were never recorded. Two alternatives gave both outcomes the same delay, or reported events later than non-events. These values are assumptions, not estimates.

**Deterioration.** The primary scenario was a sudden 1.5-fold increase in the true odds of the outcome for every patient, with predictions unchanged. We created it by converting real non-events into events with the required probability. Other scenarios were odds ratios of 1.25 and 2.0, a gradual rise over 120 days, a prevalence shift, and a feed failure in which half of patients received another patient's prediction.

**Changes without deterioration.** These were a sicker case mix, volume multiplied by 1.5 or 0.67, faster or slower labels (mean lag 1 or 15 days), and better or worse capture of events (100% or 75%).

### Monitoring strategies

Each strategy was run as a CUSUM designed for an odds ratio of 1.5 and as a rolling 60-day ratio of observed to expected events (O:E). Both looked only for excess events.

- *Oracle:* every outcome is known at once. This is unattainable and shows how long the evidence itself takes to accumulate.
- *Complete-case:* the CUSUM scores each patient on the day the label arrives. The O:E uses labelled patients among those predicted in the last 60 days.
- *Maturity window:* patients are assessed a fixed time after prediction, using labels received by then. The window was the shortest by which at least 95% of eventually recorded labels had arrived for both outcomes: {V('results','settings/M/event_first','i')} days in the main setting, {V('results','settings/M/same_delay','i')} with equal delays and {V('results','settings/M/event_late','i')} with late events.
- *Delay-adjusted:* a patient still waiting contributes partial information, because each day without a recorded event makes an event less likely. The CUSUM used the full likelihood of what had been recorded, given the assumed delays and missingness. The O:E compared events so far with the number expected to have been recorded by then.

### Matching false alarms

Each chart's limit was set so that 10% of 4,000 no-change streams alarmed within the 365 monitored days, under the same volume and label process. An independent 2,000 streams checked it. Limits were then held fixed.

### Outcomes and analysis

The primary outcome was mean detection time, with undetected streams counted as 365 days. The primary contrast was the maturity-window CUSUM minus the delay-adjusted CUSUM in the main setting, paired by stream. We prespecified 7 days as the smallest meaningful difference. The *label cost* of a strategy is its mean detection time minus that of the oracle. For changes without deterioration we report the probability of a false alarm within 365 days and call 20%, twice the nominal value, a material increase.

Scenarios used 2,000 streams. With the standard deviation of paired differences assumed in the protocol (25 days), the Monte Carlo standard error is about 0.6 days. Intervals are percentile bootstrap intervals (1,000 resamples of both the limit-setting and test streams). They describe simulation error, not uncertainty about real hospitals. Only the primary contrast was confirmatory. We also tested charts given a wrong delay model, false-alarm probabilities of 5% and 20%, and five further divisions of the data with models retrained.

A separately written program reimplemented the monitors patient by patient and recomputed the main results. An AI system wrote both programs.

## Results

### Models and false-alarm matching

The readmission model discriminated modestly (area under the receiver operating characteristic curve {MD('diabetes','auroc')}) and the mortality model well ({MD('icu','auroc')}); both were close to calibrated (Table 1). In independent no-change streams, false-alarm probabilities in the main setting were {F('none','adjusted_cusum')} to {F('none','maturity_cusum')} for the four CUSUMs and {F('none','maturity_oe')} to {F('none','oracle_oe')} for the four O:E charts, close to the intended 10%.

### Time to detection

In the primary scenario the maturity-window CUSUM detected deterioration after a mean of {D('step15','maturity_cusum',True)} days and the delay-adjusted CUSUM after {D('step15','adjusted_cusum',True)} days. The difference was {prim}, beyond the 7-day margin (Table 2). It was similar with yearly false-alarm probabilities of 5% ({V('results','fap_sensitivity/0.05/maturity-adjusted_cusum')} days) and 20% ({V('results','fap_sensitivity/0.2/maturity-adjusted_cusum')} days), and ranged from {rg('diabetes')} days across six data divisions. In the mortality model at 10 patients per day it was {K('maturity-adjusted_cusum',ds='icu',v=10)}, with a range of {rg('icu')} days across divisions.

The complete-case CUSUM was almost as fast as the delay-adjusted CUSUM ({D('step15','complete_cusum')} days; difference {K('complete-adjusted_cusum',inner=True)}). This has a simple explanation. If the delay and the chance of recording are the same for events and non-events, a waiting patient carries no information and the two charts are identical. When they differ but remain stable, much of the resulting bias is absorbed when the limit is set. The gap was larger when events were reported late ({K('complete-adjusted_cusum',inner=True,pr='event_late')}) and for a small deterioration ({K('complete-adjusted_cusum','step125',inner=True)}).

Adjustment was not always faster. With late-reported events, the adjusted O:E chart was slower than the maturity-window O:E chart by {K('maturity-adjusted_oe',neg=True,pr='event_late')}, probably because few recent events had been recorded and the ratio was unstable.

### Evidence time and label cost

The oracle needed {D('step15','oracle_cusum',v=10)}, {D('step15','oracle_cusum')} and {D('step15','oracle_cusum',v=100)} days at 10, 30 and 100 patients per day (Figure 1). Label cost hardly moved: {L('step15','adjusted_cusum',v=10)}, {L('step15','adjusted_cusum')} and {L('step15','adjusted_cusum',v=100)} days for the delay-adjusted CUSUM and {L('step15','maturity_cusum',v=10)}, {L('step15','maturity_cusum')} and {L('step15','maturity_cusum',v=100)} for the maturity window, about the length of the window. Labels therefore accounted for {sh(10)} of the adjusted chart's detection time at the smallest volume and {sh(100)} at the largest.

### Operational changes without deterioration

No strategy was robust to every change (Table 3, Figure 2).

**Slower labels.** When mean administrative lag rose from 5 to 15 days, the 43-day maturity-window CUSUM raised a false alarm in all 2,000 streams. The delay-adjusted CUSUM did so in {F('slower','adjusted_cusum')} and the complete-case CUSUM in {F('slower','complete_cusum')}. The maturity window failed because non-events are confirmed last. With the longer lag, {cap(15,'nonevent')} of recorded non-events but {cap(15,'event')} of recorded events arrived by day 43, compared with {cap(5,'nonevent')} and {cap(5,'event')} before. The labelled patients therefore appeared to have too many events. A tripled lag was not required. In a post hoc analysis, a mean lag of 7 days gave a false-alarm probability of {dose('7','maturity_cusum')} for this chart, against {dose('7','adjusted_cusum')} for the delay-adjusted CUSUM; 10 days gave {dose('10','maturity_cusum')} and {dose('10','adjusted_cusum')} (Supplementary Table S3). With equal delays for both outcomes, slower labels had no such effect on this chart ({F('slower','maturity_cusum',pr='same_delay')}).

**Volume.** A 50% rise in volume produced false alarms in {F('vol_up','complete_cusum')} of complete-case CUSUM streams, because the events of the additional patients arrived before their non-events. The delay-adjusted ({F('vol_up','adjusted_cusum')}) and maturity-window ({F('vol_up','maturity_cusum')}) CUSUMs were unaffected. When events were reported late the direction reversed: a fall in volume caused the false alarms ({F('vol_down','complete_cusum',pr='event_late')}). O:E charts also alarmed more when volume fell, but so did the oracle ({F('vol_down','oracle_oe')}). That reflects a noisier ratio in a smaller sample, not delay.

**Event capture.** When capture of events improved from 90% to 100%, all three label-based CUSUMs gave false alarms in {F('asc_up','complete_cusum')} to {F('asc_up','maturity_cusum')} of streams, and the O:E charts in {F('asc_up','complete_oe')} to {F('asc_up','adjusted_oe')}. No strategy can separate better recording from more events using labels alone.

**Faster labels.** We had predicted that faster labels would mislead the delay-adjusted charts. This was true for the O:E chart ({F('faster','adjusted_oe')}) but not for the CUSUM ({F('faster','adjusted_cusum')}).

In the mortality model at 10 patients per day the pattern was similar, with a smaller effect of higher volume (Supplementary Table S1). There, a sicker case mix also raised the oracle CUSUM's false-alarm probability to {F('casemix','oracle_cusum',ds='icu',v=10)}, which reflects small calibration errors among high-risk patients in the pool rather than delay.

### Deterioration hidden by operational change

When capture of events fell to 75% at the time of deterioration, mean detection time rose to {D('step15+asc_down','adjusted_cusum')} days for the delay-adjusted CUSUM, {D('step15+asc_down','maturity_cusum')} for the maturity window and {D('step15+asc_down','complete_cusum')} for complete-case (Figure 3, Supplementary Table S2). Slower labels nearly blinded the delay-adjusted O:E chart, which detected deterioration within a year in {F('step15+slower','adjusted_oe')} of streams instead of {F('step15','adjusted_oe')}. The 43-day maturity CUSUM alarmed earlier under slower labels ({D('step15+slower','maturity_cusum')} days), but it alarmed without deterioration too, so this is not better detection.

No chart detected the feed failure in the readmission model: alarms were raised in {F('feed','maturity_cusum')} to {F('feed','complete_cusum')} of CUSUM streams. Mixing up patients' predictions leaves total observed and expected events in balance.

### Wrong delay models

With limits recalculated, ignoring administrative lag or assuming complete recording cost the delay-adjusted CUSUM little ({D('step15','adj_nolag_cusum')} and {D('step15','adj_fullasc_cusum')} days, against {D('step15','adjusted_cusum')}). With the limit taken from the correct model instead, ignoring the lag raised the false-alarm probability to {V('results',X('none')+'adj_nolag_cusum/p365_limit_from_correct_chart',1,100)}% and assuming complete recording lowered it to {V('results',X('none')+'adj_fullasc_cusum/p365_limit_from_correct_chart',1,100)}%.

### Two possible remedies

Both analyses in this section were post hoc.

**Learning the delay.** The delay-adjusted charts above assumed a fixed delay distribution. We tested a version that estimates it each day from the arrival dates of the last 60 days, separately for events and non-events, with the standard correction for recent patients whose labels have not had time to arrive. The window length was fixed in writing beforehand and no other was tried; 1,000 streams were used per setting. In stable operation it cost little: mean detection time was {LR('step15')} days, {LC('step15')} longer than with the delay known. It did not solve the problem of slower labels (Table 4). The CUSUM gave false alarms in {LF('slower','learned_cusum',True)} of streams, compared with {LF('slower','known_cusum')} for the fixed version. The reason is timing. Non-events are not confirmed for at least 30 days, so a slowdown in their labels cannot be seen, let alone learned, before then. Sixty days after the slowdown the estimated share of non-events arriving by day 43 was still {LE('estimated/60')}, against a true {LE('true_new')}, and it took about 120 days to converge. Most of the false alarms came earlier: {LB('slower',60)} of streams had alarmed by day 60 and {LB('slower',90)} by day 90.

Learning helped the O:E chart more. With faster labels its false alarms fell from {LF('faster','known_oe')} to {LF('faster','learned_oe')}. With slower labels and real deterioration, mean detection time fell from {LR('step15+slower','known_oe')} to {LR('step15+slower','learned_oe')} days, although without deterioration its false alarms rose from {LF('slower','known_oe')} to {LF('slower','learned_oe')}. Learning made little difference when event capture improved ({LF('asc_up')} for the CUSUM). It could not have: the share of events that is never recorded cannot be estimated from labels alone, because missing events look the same as events that did not happen.

**A longer window.** After seeing the failure under slower labels, we tested a 75-day window, long enough for {cap(15,'nonevent_by_75')} of recorded non-events even with the longer lag. Its CUSUM false-alarm probability was {PF('slower')} with slower labels, {PF('faster')} with faster labels and {PF('vol_up')} with higher volume. Improved event capture still caused false alarms ({PF('asc_up')}). Mean detection time was {PD('step15')} days, twice that of the delay-adjusted CUSUM.

## Discussion

In these simulated streams, a delay-adjusted chart found a 1.5-fold rise in the odds of an outcome about 19 days sooner than a chart that waited for labels to mature. That result agrees with earlier work in surgery [@steinerjones2010] and extends it to machine-learned risk models with incomplete, outcome-dependent labels. It is a confirmation, not a discovery. Two other findings are less familiar.

First, more patients did not shorten the wait for labels. Larger volume made evidence accumulate much faster, but label cost stayed almost constant. A large hospital network that wants faster detection of a 30-day outcome gains more from quicker labels, or from earlier outcomes, than from pooling more sites.

Second, waiting is not automatically the safe choice. A window chosen because 95% of labels arrive within it depends on that remaining true. When non-events are confirmed last, a delay of two extra days removed enough non-events to roughly triple false alarms. The window needs to suit the slowest plausible reporting, not the usual reporting, and in our setting that protection cost about 50 days compared with the delay-adjusted chart.

More generally, matching charts on false alarms, the usual basis of comparison, says little about how they behave when operations change. Each strategy embeds an assumption: complete-case monitoring assumes steady volume and reporting, a maturity window assumes a stable upper limit on delay, and adjustment assumes a known delay distribution. Learning the delay from recent dates weakens that last assumption but does not remove it, because a slowdown can only be learned after the slower labels arrive, and by then the alarm may have sounded. All assume stable capture of events. The last is hard to escape. An improved data feed and a deteriorating model produce the same labels.

### Practical implications

These findings suggest, but do not prove, some steps for monitoring teams. Record when each label arrived, not only its value, and chart the reporting delay and the proportion of patients ever labelled, separately for events and non-events where possible. Before acting on an alarm, check whether volume, turnaround or data sources changed. When a change in turnaround is planned or detected, pausing or re-basing the chart may be safer than letting it adapt by itself. Recalculate limits after any planned change in outcome capture. For the maturity approach, assess a patient group only when enough of its labels have arrived, not when a fixed number of days has passed. We did not test these steps. Comparing observed with expected events alone is also insufficient, as the undetected feed failure shows; a measure of discrimination or input checks would be needed.

### Limitations

The largest limitation is that everything about time was simulated. The delay, missingness and change values were chosen to be plausible and were not measured in a hospital. The numbers of days should not be transferred to a real service; the directions and mechanisms are more likely to hold, and can be recomputed for local values with the code. Streams were resampled from one pool per model and lacked seasons, weekdays, clustering, repeat patients and gradual staff adaptation, all of which would add variation and probably false alarms. Operational changes were abrupt and permanent. Clinicians did not respond to predictions; treatment prompted by a model alters the outcomes used to judge it, which needs different methods [@fengcmi2022].

The main delay-adjusted chart knew the true delay model, which favours it under stable operation. The learned version was tested with one estimator, one window length and abrupt changes only, and it still assumed the correct proportions of labels never recorded; a shorter window, a parametric model or a rule that withholds alarms while the delay is shifting might do better. We studied only excess events, one CUSUM design and one O:E window. The primary deterioration matched the odds ratio for which the CUSUM was designed, which favours CUSUMs over O:E charts. Missing labels were never recorded; in some systems an unrecorded event is instead filed as a non-event, which we did not simulate. Both datasets are old, public and from the United States, and the readmission model discriminated weakly, although the main results were similar in the stronger mortality model. Our literature search was not a systematic review.

### Conclusion

How long a deteriorating model goes unnoticed depends on how outcomes are recorded as well as on the monitoring statistic. In these simulations the fastest strategies and the apparently cautious one all failed when recording changed. Monitoring a clinical model should include monitoring the arrival of its outcomes.

## Data and code availability

Both datasets are public: Diabetes 130-US hospitals (UCI Machine Learning Repository) and the PhysioNet/Computing in Cardiology Challenge 2012, version 1.0.0. Code, protocol, aggregate results and verification are in the project repository [AUTHOR TO CONFIRM public location]. No patient-level data are redistributed.

## Ethics

[AUTHOR TO CONFIRM: secondary analysis of public de-identified data; institutional determination, if required.]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) carried out the literature search, wrote the protocol and code, ran the analyses, drafted the manuscript and performed the internal review under the author's direction. The verification program was also written and run by the AI system and is not verification by a second person. [AUTHOR TO CONFIRM personal review of the code, results and references before submission.]

## References

@@REFS@@

## Tables

**Table 1. Data and models (main data division).**

{T1}

AUROC, area under the receiver operating characteristic curve.

**Table 2. Mean days to detection.** Unless stated, readmission model, 30 patients per day, events recorded first, odds ratio 1.5. Undetected streams count as 365 days; 2,000 streams per row.

{T2}

**Table 3. False-alarm probability within 365 days (%) after changes without deterioration.** Readmission model, 30 patients per day, events recorded first. The first five result columns are CUSUM charts. Limits were set for 10% under stable operation. Confidence intervals are in 08_Tables/table3_false_alarm_probability.csv.

{T3}

**Table 4. Known and learned label delay (post hoc).** False-alarm probability within 365 days (%) and mean days to detection. Readmission model, 30 patients per day, events recorded first, 1,000 streams per row; limits from 2,000 streams. "Known" means the delay distribution before the change.

{LT}

## Figure legends

![**Figure 1. Detection time divided into evidence time and label cost.** CUSUM charts, readmission model, odds ratio 1.5. Grey: mean detection time with instant labels (oracle). Colour: additional days due to delayed and missing labels. Bars show 95% simulation intervals for the total. Components may not sum exactly because of rounding.](../07_Figures/figure1_decomposition.png)

![**Figure 2. False alarms when hospital operations change but the model does not deteriorate.** (A) CUSUM charts; (B) rolling 60-day observed:expected charts. Readmission model, 30 patients per day. Dashed line: intended 10%. Dotted line: 20%, the prespecified threshold for a material increase. Open circles: post hoc 75-day window (not run for case mix). Horizontal lines: 95% simulation intervals.](../07_Figures/figure2_benign_changes.png)

![**Figure 3. Deterioration alone and combined with an operational change.** Cumulative percentage of streams in which each CUSUM had alarmed after a sudden 1.5-fold rise in the odds of the outcome: (A) alone; (B) with volume reduced to 0.67; (C) with mean label lag rising from 5 to 15 days; (D) with event capture falling from 90% to 75%. In (C) the maturity-window and delay-adjusted charts also raise false alarms without deterioration (Table 3).](../07_Figures/figure3_masking.png)
"""
order=[]
def cite(m):
    o=[]
    for k in re.findall(r"@([a-z]+\d{4})",m.group(0)):
        if k not in order: order.append(k)
        o.append(order.index(k)+1)
    return "["+", ".join(map(str,sorted(o)))+"]"
T=re.sub(r"\[@[^\]]+\]",cite,T); assert not set(REF)-set(order),set(REF)-set(order)
def fmt(i,r):
    a=", ".join(r["authors"][:6])+(", et al" if len(r["authors"])>6 else ""); s=f"{i}. {a}. {r['title'].rstrip('.')}. {r['journal']}. {r['year']}"
    if r["volume"]: s+=f";{r['volume'].replace('Volume ','')}"
    if r["pages"]: s+=f":{r['pages']}"
    d=r["doi_or_arxiv"]; return s+(". "+d if d.startswith("arXiv") else ". doi:"+d)
T=T.replace("@@REFS@@","\n".join(fmt(i+1,REF[k]) for i,k in enumerate(order)))
# supplement
C2=lambda p,m=100: V("results",p[0]+p[1],1,m)+" ("+CI("results",p[0]+p[1]+"_ci",1,m)+")"
ST=("oracle","complete","maturity","adjusted"); hd="| Scenario | Chart | Oracle | Complete-case | Maturity window | Delay-adjusted |\n|--------------------|----------|----------|----------|----------|----------|\n"; ch=("cusum","oe")
ben=("none","casemix","vol_up","vol_down","faster","slower","asc_up","asc_down"); bad=("step15","step125","step20","gradual","prevalence","feed","step15+vol_down","step15+slower","step15+asc_down")
S="# Supplement\n\nScenario codes: casemix, sicker patients; vol_up/vol_down, volume ×1.5/×0.67; faster/slower, mean lag 1/15 days; asc_up/asc_down, event capture 100%/75%; step15 etc., odds ratio 1.5; feed, half of predictions swapped. Brackets: 95% simulation intervals.\n\n**Table S1. False-alarm probability within 365 days (%), ICU mortality model, 10 patients per day, events recorded first.**\n\n"+hd
S+="\n".join("| "+x+" | "+c+" | "+" | ".join(C2((X(x,ds="icu",v=10),f"{k}_{c}/p365")) for k in ST)+" |" for x in ben for c in ch)
S+="\n\n**Table S2. Deterioration alarmed within 90 days (%) and median days to alarm, readmission model, 30 patients per day, events recorded first.**\n\n"+hd
S+="\n".join("| "+x+" | "+c+" | "+" | ".join(C2((X(x),f"{k}_{c}/p90"))+"; median "+V("results",X(x)+f"{k}_{c}/median",0) for k in ST)+" |" for x in bad for c in ch)
S+="\n\nA median of 365 means that at least half of streams never alarmed.\n\n**Table S3 (post hoc). False-alarm probability (%) by new mean label lag, no deterioration.** Baseline mean lag is 5 days.\n\n| Mean lag | Chart | Oracle | Complete-case | Maturity window (43 d) | Delay-adjusted | Non-events / events arrived by day 43 |\n|----------------------------|----------|----------|----------|----------|----------|----------|\n"
for l in ("7","10","15"):
    for c in ch: S+=f"| {l} | {c} | "+" | ".join(dose(l,f"{k}_{c}")[:-1] if l!="15" else F("slower",f"{k}_{c}",pct="") for k in ST)+f" | {cap(l,'nonevent')} / {cap(l,'event')} |\n"
S+="\n**Table S4 (post hoc). Learned-delay CUSUM: false alarms over time after labels slow (cumulative %).**\n\n| Chart | Setting | Day 30 | Day 45 | Day 60 | Day 75 | Day 90 | Day 120 | Day 180 | Day 365 |\n|----------------------------|----------|----------|----------|----------|----------|----------|----------|----------|----------|\n"
for m in("known_cusum","learned_cusum"):
    for q in("none","slower"): S+=f"| {m} | {q} | "+" | ".join(LB(q,d,m)[:-1] for d in(30,45,60,75,90,120,180,365))+" |\n"
S+="\nEstimated share of recorded non-events arriving by day 43 after the slowdown (true value before, "+LE("assumed_old")+"; after, "+LE("true_new")+"): "+"; ".join(f"day {d}, {LE('estimated/'+str(d))}" for d in(45,60,75,90,105,120))+".\n"
# resolve markers and write the audit
rows=[]
def resolve(t,loc):
    out=[]
    for ln,l in enumerate(t.split("\n"),1):
        def one(m):
            f,p,mu,x,tx=AUD[int(m[1])]; c=re.sub(r"⟦\d+⟧","#",l[:m.start()])[-45:]; rows.append([f"{loc} line {ln}",c,tx,"05_Results/results.json" if f=="derived" else f"05_Results/{f}.json",p,mu,x]); return tx
        out.append(re.sub(r"⟦(\d+)⟧",one,l))
    return "\n".join(out)
T=resolve(T,"manuscript"); S=resolve(S,"supplement")
main=R["main"]; P0="diabetes|0|30|event_first|"; LW=FILES["posthoc_long_window"]
CHK=[("about 19 days sooner","primary/estimate",R["primary"]["estimate"],18.5,19.5),("about 50 days compared with","75-day minus adjusted RMDT",LW["step15"]["maturity75_cusum"]["rmdt"]-main[P0+"step15"]["adjusted_cusum"]["rmdt"],49,51),
("roughly triple false alarms","dose 7 maturity / checked nominal",FILES["posthoc_lag_dose"]["p365"]["7"]["maturity_cusum"]/R["check"][P0+"none"]["maturity_cusum"]["p365"],2.7,3.5),("in all 2,000 streams","slower maturity p365",main[P0+"slower"]["maturity_cusum"]["p365"],1,1),
("twice that of the delay-adjusted CUSUM","ratio of RMDT",LW["step15"]["maturity75_cusum"]["rmdt"]/main[P0+"step15"]["adjusted_cusum"]["rmdt"],1.95,2.05),("about 120 days to converge","estimate at day 120 minus truth",LD["nonevent_share_arrived_by_day43"]["estimated"]["120"]-LD["nonevent_share_arrived_by_day43"]["true_new"],-.02,.02)]
for t,w,x,lo,hi in CHK: assert t in T,t; assert lo<=x<=hi,(t,x); rows.append(["typed in manuscript",t,t,"derived",w,1,x])
csv.writer(open(f"{H}/../NUMERICAL_AUDIT.csv","w")).writerows([["location","context","reported","source_file","source_path","multiplier","raw_value"]]+rows)
assert "⟦" not in T+S; open(f"{H}/../09_Manuscript/manuscript.md","w").write(T)
subprocess.run(["pandoc","manuscript.md","-o","manuscript.docx","--resource-path",".:.."],cwd=f"{H}/../09_Manuscript",check=True)
ps=f"{H}/../package.src.md"; mk="=== 10_Supplement/supplement.md\n"
if os.path.exists(ps): t=open(ps).read(); open(ps,"w").write(t.split(mk)[0]+mk+S)
ab=re.sub(r"[*#]","",T.split("## Abstract")[1].split("## Introduction")[0]); bd=T.split("## Introduction")[1].split("## Data and code")[0]
print("abstract",len(ab.split()),"body",len(bd.split()),"audited",len(rows))
