"""Renders 09_Manuscript/manuscript.md. Every result is pulled from 05_Results at render time."""
import os,json,re
H=os.path.dirname(os.path.abspath(__file__)); J=lambda n: json.load(open(f"{H}/../{n}"))
R=J("05_Results/results.json"); PH=J("05_Results/posthoc_long_window.json"); DO=J("05_Results/posthoc_lag_dose.json"); REF={r["key"]:r for r in J("01_Literature/references.json")}
def E(s,ds="diabetes",v=30,pr="event_first"): return (R["check"] if s=="none" else R["main"])[f"{ds}|0|{v}|{pr}|{s}"]
def n(x,d=1): return f"{x:.{d}f}".replace("-","−")
def D(s,m,ci=False,**k):
    e=E(s,**k)[m]; return n(e["rmdt"])+(f" (95% CI {n(e['rmdt_ci'][0])} to {n(e['rmdt_ci'][1])})" if ci else "")
def F(s,m,ci=False,**k):
    e=E(s,**k)[m]; return n(100*e["p365"])+"%"+(f" (95% CI {n(100*e['p365_ci'][0])} to {n(100*e['p365_ci'][1])})" if ci else "")
def Q(s,m,**k): return n(100*E(s,**k)[m]["p90"])+"%"
def L(s,m,**k): return n(E(s,**k)[m]["label_cost"])
def K(c,s="step15",**k): e=E(s,**k)["contrasts"][c]; return f"{n(e['estimate'])} days (95% CI {n(e['ci'][0])} to {n(e['ci'][1])})"
def PF(s,m="maturity75_cusum"): return n(100*PH[s][m]["p365"])+"%"
def PD(s,m="maturity75_cusum"): return n(PH[s][m]["rmdt"])
P=R["primary"]; prim=f"{n(P['estimate'])} days (95% CI {n(P['ci'][0])} to {n(P['ci'][1])})"
md0=R["models"]["0"]; cap=DO["captured_by_day_43_among_arriving"]; pc=lambda x:n(100*x,0)+"%"; dose=lambda l,m:n(100*DO["p365"][l][m])+"%"
sh=lambda v: n(100*E("step15",v=v)["adjusted_cusum"]["label_cost"]/E("step15",v=v)["adjusted_cusum"]["rmdt"],0)+"%"
sp=R["splits"]; rg=lambda a:f"{n(min(a))} to {n(max(a))}"; fs=R["fap_sensitivity"]
def row(lbl,s,ch,**k): return f"| {lbl} | "+" | ".join(D(s,f"{x}_{ch}",**k) for x in("oracle","complete","maturity","adjusted"))+f" | {K(f'maturity-adjusted_{ch}',s,**k).replace(' days','').replace('95% CI ','')} |"
T2="\n".join(["| Setting | Oracle | Complete-case | Maturity window | Delay-adjusted | Maturity minus adjusted (95% CI) |","|---|---|---|---|---|---|",
 "| **CUSUM** | | | | | |",row("Readmission, 10/day","step15","cusum",v=10),row("**Readmission, 30/day (primary)**","step15","cusum"),row("Readmission, 100/day","step15","cusum",v=100),
 row("Same delay for both outcomes","step15","cusum",pr="same_delay"),row("Events reported late","step15","cusum",pr="event_late"),row("Odds ratio 1.25","step125","cusum"),row("Odds ratio 2.0","step20","cusum"),row("Gradual rise over 120 days","gradual","cusum"),row("Prevalence shift","prevalence","cusum"),
 row("ICU mortality, 10/day","step15","cusum",ds="icu",v=10),row("ICU mortality, 30/day","step15","cusum",ds="icu",v=30),"| **Rolling 60-day O:E** | | | | | |",row("Readmission, 30/day","step15","oe"),row("Events reported late","step15","oe",pr="event_late"),row("ICU mortality, 10/day","step15","oe",ds="icu",v=10)])
def r3(lbl,s): return f"| {lbl} | "+" | ".join(F(s,f"{x}_cusum")[:-1] for x in("oracle","complete","maturity","adjusted"))+f" | {PF(s)[:-1] if s in PH else 'not run'} | "+" | ".join(F(s,f"{x}_oe")[:-1] for x in("complete","maturity","adjusted"))+" |"
T3="\n".join(["| Change, no deterioration | Oracle | Complete-case | Maturity 43 d | Delay-adjusted | Maturity 75 d (post hoc) | O:E complete-case | O:E maturity 43 d | O:E delay-adjusted |","|---|---|---|---|---|---|---|---|---|"]+[r3(*x) for x in(("None (independent check)","none"),("Sicker case mix","casemix"),("Volume ×1.5","vol_up"),("Volume ×0.67","vol_down"),("Labels faster, lag 5→1 d","faster"),("Labels slower, lag 5→15 d","slower"),("Event capture 90→100%","asc_up"),("Event capture 90→75%","asc_down"))])
T1="\n".join(["| | Readmission within 30 days | In-hospital death, ICU |","|---|---|---|"]+[f"| {l} | {f(md0['diabetes'])} | {f(md0['icu'])} |" for l,f in (("Source records",lambda m:f"{m['rows']:,}"),("Eligible patients",lambda m:f"{m['eligible']:,}"),("Training / calibration",lambda m:f"{m['train']:,} / {m['calib']:,}"),("Held-out pool (events)",lambda m:f"{m['pool']:,} ({m['pool_events']:,})"),("Event rate",lambda m:n(100*m['event_rate'])+"%"),("AUROC",lambda m:n(m['auroc'],2)),("Observed:expected",lambda m:n(m['OE'],2)),("Calibration slope",lambda m:n(m['cal_slope'],2)))])
T=f"""# How long can a clinical risk model deteriorate unnoticed when outcomes arrive late? A simulation study of delayed and incomplete labels

Naman Baraya, Washington University School of Medicine in St. Louis

*Running title:* Monitoring clinical AI with delayed outcomes

## Abstract

**Background.** Hospitals check deployed risk models against patient outcomes, but outcomes arrive late, events and non-events arrive at different times, and some never arrive. Using partial follow-up is known to detect change sooner than waiting. What that speed costs when hospital operations change is less clear.

**Methods.** We trained models for 30-day readmission ({md0['diabetes']['eligible']:,} patients) and intensive care mortality ({md0['icu']['eligible']:,} patients) on public data. Held-out patients were resampled into simulated daily streams; dates, label delays, missing labels and deterioration were all simulated. Cumulative sum (CUSUM) and rolling observed:expected charts used labels received so far (complete-case), a fixed maturity window, or a delay-adjusted likelihood. All limits gave a 10% yearly false-alarm probability while operations were stable. The primary outcome was mean time to detect a 1.5-fold rise in the odds of the outcome.

**Results.** At 30 patients per day, the maturity-window CUSUM took {D('step15','maturity_cusum')} days and the delay-adjusted CUSUM {D('step15','adjusted_cusum')}, a difference of {prim}. A chart with instant labels took {D('step15','oracle_cusum')}. Raising volume tenfold cut that instant-label time from {D('step15','oracle_cusum',v=10)} to {D('step15','oracle_cusum',v=100)} days but left the extra time due to late labels (label cost) of the delay-adjusted chart at {L('step15','adjusted_cusum',v=100)} to {L('step15','adjusted_cusum',v=10)} days. With no deterioration, slower labels caused false alarms in {F('slower','maturity_cusum')[:-3]}% of maturity-window (43-day) streams, higher volume in {F('vol_up','complete_cusum')} of complete-case streams, and better event capture in {F('asc_up','complete_cusum')} to {F('asc_up','maturity_cusum')} of streams across the three label-based CUSUMs. A post hoc 75-day window CUSUM had no material rise in false alarms except after better event capture, but took {PD('step15')} days.

**Conclusions.** In these simulations, matched false-alarm rates held only while label reporting stayed stable. Reporting speed and completeness should be monitored alongside the model.

## Introduction

A hospital that deploys a risk model needs to know when the model stops being right. Calibration, the agreement between predicted and observed risk, can worsen over years even when a model still ranks patients well [@davis2017]. Continual monitoring is therefore widely recommended [@feng2022], although a recent review found that the design of monitoring systems is seldom justified by how well they perform [@feng2025].

Most methods for detecting calibration drift start when the outcome is known [@davis2020; @franck2025]. In practice there is a gap. A readmission is recorded on the day the patient returns, but the absence of a readmission is only certain after 30 days. A death outside hospital may appear months later, through a registry, or never. During this gap a team has three options: analyse the labels it has, wait until nearly all labels are in, or model the delay.

Parts of this problem are solved. Risk-adjusted cumulative sum (CUSUM) charts are established for surgical and hospital outcomes [@steiner2000; @rasmussen2018]. Time-to-event versions use partial follow-up [@biswas2008; @gandy2010]. Steiner and Jones compared charts with the same false-alarm behaviour in a cardiac surgery example: charts that updated continuously signalled a doubling of the odds of death after a median of 56 to 62 days, against 77 days for a chart that waited 30 days for each patient [@steinerjones2010]. Outbreak surveillance has similar corrections for reporting delay [@noufaily2016; @salmon2015], and online advertising has models for delayed conversions [@chapelle2014]. Recent preprints show that immature labels can be mistaken for drift [@yin2026], that delay corrections can mislead comparisons of two models [@dong2026], that delayed labels bias stream metrics [@prati2026], and that monitoring without labels cannot see a change confined to the outcome [@solozobov2026].

These comparisons mostly set and test the alarm limit under one stable reporting process. Hospitals are not stable. Admissions rise, a coding backlog develops, or a new data feed captures events that used to be missed. None of these means the model has deteriorated, but each changes which labels have arrived.

We asked three questions. How long does deterioration go undetected under each strategy when false alarms are matched? How much of that time is spent waiting for labels, rather than accumulating evidence? And what happens to each strategy when hospital operations change and the model does not?

## Methods

### Design

This is a simulation study built on real patients and real model predictions, reported with reference to published guidance for simulation studies [@morris2019]. The scenarios, primary outcome and primary contrast were fixed in a version-controlled internal protocol before any stream was simulated. The protocol was not publicly registered. Three later additions are listed in it: two post hoc analyses, identified below, and a note that one planned misspecified chart is algebraically identical to a chart already included.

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
- *Maturity window:* patients are assessed a fixed time after prediction, using labels received by then. The window was the shortest by which at least 95% of eventually recorded labels had arrived for both outcomes: {R['settings']['M']['event_first']} days in the main setting, {R['settings']['M']['same_delay']} with equal delays and {R['settings']['M']['event_late']} with late events.
- *Delay-adjusted:* a patient still waiting contributes partial information, because each day without a recorded event makes an event less likely. The CUSUM used the full likelihood of what had been recorded, given the assumed delays and missingness. The O:E compared events so far with the number expected to have been recorded by then.

### Matching false alarms

Each chart's limit was set so that 10% of 4,000 no-change streams alarmed within the 365 monitored days, under the same volume and label process. An independent 2,000 streams checked it. Limits were then held fixed.

### Outcomes and analysis

The primary outcome was mean detection time, with undetected streams counted as 365 days. The primary contrast was the maturity-window CUSUM minus the delay-adjusted CUSUM in the main setting, paired by stream. We prespecified 7 days as the smallest meaningful difference. The *label cost* of a strategy is its mean detection time minus that of the oracle. For changes without deterioration we report the probability of a false alarm within 365 days and call 20%, twice the nominal value, a material increase.

Scenarios used 2,000 streams. With the standard deviation of paired differences assumed in the protocol (25 days), the Monte Carlo standard error is about 0.6 days. Intervals are percentile bootstrap intervals (1,000 resamples of both the limit-setting and test streams). They describe simulation error, not uncertainty about real hospitals. Only the primary contrast was confirmatory. We also tested charts given a wrong delay model, false-alarm probabilities of 5% and 20%, and five further divisions of the data with models retrained.

A separately written program reimplemented the monitors patient by patient and recomputed the main results. An AI system wrote both programs.

## Results

### Models and false-alarm matching

The readmission model discriminated modestly (area under the receiver operating characteristic curve {n(md0['diabetes']['auroc'],2)}) and the mortality model well ({n(md0['icu']['auroc'],2)}); both were close to calibrated (Table 1). In independent no-change streams, false-alarm probabilities in the main setting were {F('none','adjusted_cusum')} to {F('none','maturity_cusum')} for the four CUSUMs and {F('none','maturity_oe')} to {F('none','oracle_oe')} for the four O:E charts, close to the intended 10%.

### Time to detection

In the primary scenario the maturity-window CUSUM detected deterioration after a mean of {D('step15','maturity_cusum',True)} days and the delay-adjusted CUSUM after {D('step15','adjusted_cusum',True)} days. The difference was {prim}, beyond the 7-day margin (Table 2). It was similar with yearly false-alarm probabilities of 5% ({n(fs['0.05']['maturity-adjusted_cusum'])} days) and 20% ({n(fs['0.2']['maturity-adjusted_cusum'])} days), and ranged from {rg(sp['diabetes'])} days across six data divisions. In the mortality model at 10 patients per day it was {K('maturity-adjusted_cusum',ds='icu',v=10)}, with a range of {rg(sp['icu'])} days across divisions.

The complete-case CUSUM was almost as fast as the delay-adjusted CUSUM ({D('step15','complete_cusum')} days; difference {K('complete-adjusted_cusum').replace(' (95% CI',', 95% CI').rstrip(')')}). This has a simple explanation. If the delay and the chance of recording are the same for events and non-events, a waiting patient carries no information and the two charts are identical. When they differ but remain stable, much of the resulting bias is absorbed when the limit is set. The gap was larger when events were reported late ({K('complete-adjusted_cusum',pr='event_late').replace(' (95% CI',', 95% CI').rstrip(')')}) and for a small deterioration ({K('complete-adjusted_cusum','step125').replace(' (95% CI',', 95% CI').rstrip(')')}).

Adjustment was not always faster. With late-reported events, the adjusted O:E chart was slower than the maturity-window O:E chart by {n(-E('step15',pr='event_late')['contrasts']['maturity-adjusted_oe']['estimate'])} days (95% CI {n(-E('step15',pr='event_late')['contrasts']['maturity-adjusted_oe']['ci'][1])} to {n(-E('step15',pr='event_late')['contrasts']['maturity-adjusted_oe']['ci'][0])}), because few recent events had been recorded and the ratio was unstable.

### Evidence time and label cost

The oracle needed {D('step15','oracle_cusum',v=10)}, {D('step15','oracle_cusum')} and {D('step15','oracle_cusum',v=100)} days at 10, 30 and 100 patients per day (Figure 1). Label cost hardly moved: {L('step15','adjusted_cusum',v=10)}, {L('step15','adjusted_cusum')} and {L('step15','adjusted_cusum',v=100)} days for the delay-adjusted CUSUM and {L('step15','maturity_cusum',v=10)}, {L('step15','maturity_cusum')} and {L('step15','maturity_cusum',v=100)} for the maturity window, about the length of the window. Labels therefore accounted for {sh(10)} of the adjusted chart's detection time at the smallest volume and {sh(100)} at the largest.

### Operational changes without deterioration

No strategy was robust to every change (Table 3, Figure 2).

**Slower labels.** When mean administrative lag rose from 5 to 15 days, the 43-day maturity-window CUSUM raised a false alarm in all 2,000 streams. The delay-adjusted CUSUM did so in {F('slower','adjusted_cusum')} and the complete-case CUSUM in {F('slower','complete_cusum')}. The maturity window failed because non-events are confirmed last. With the longer lag, {pc(cap['15']['nonevent'])} of recorded non-events but {pc(cap['15']['event'])} of recorded events arrived by day 43, compared with {pc(cap['5']['nonevent'])} and {pc(cap['5']['event'])} before. The labelled patients therefore appeared to have too many events. A tripled lag was not required. In a post hoc analysis, a mean lag of 7 days gave a false-alarm probability of {dose('7','maturity_cusum')} for this chart, against {dose('7','adjusted_cusum')} for the delay-adjusted CUSUM; 10 days gave {dose('10','maturity_cusum')} and {dose('10','adjusted_cusum')} (Supplementary Table S3). With equal delays for both outcomes, slower labels had no such effect on this chart ({F('slower','maturity_cusum',pr='same_delay')}).

**Volume.** A 50% rise in volume produced false alarms in {F('vol_up','complete_cusum')} of complete-case CUSUM streams, because the events of the additional patients arrived before their non-events. The delay-adjusted ({F('vol_up','adjusted_cusum')}) and maturity-window ({F('vol_up','maturity_cusum')}) CUSUMs were unaffected. When events were reported late the direction reversed: a fall in volume caused the false alarms ({F('vol_down','complete_cusum',pr='event_late')}). O:E charts also alarmed more when volume fell, but so did the oracle ({F('vol_down','oracle_oe')}). That reflects a noisier ratio in a smaller sample, not delay.

**Event capture.** When capture of events improved from 90% to 100%, all three label-based CUSUMs gave false alarms in {F('asc_up','complete_cusum')} to {F('asc_up','maturity_cusum')} of streams, and the O:E charts in {F('asc_up','complete_oe')} to {F('asc_up','adjusted_oe')}. No strategy can separate better recording from more events using labels alone.

**Faster labels.** We had predicted that faster labels would mislead the delay-adjusted charts. This was true for the O:E chart ({F('faster','adjusted_oe')}) but not for the CUSUM ({F('faster','adjusted_cusum')}).

In the mortality model at 10 patients per day the pattern was similar, with a smaller effect of higher volume (Supplementary Table S1). There, a sicker case mix also raised the oracle CUSUM's false-alarm probability to {F('casemix','oracle_cusum',ds='icu',v=10)}, which reflects small calibration errors among high-risk patients in the pool rather than delay.

### Deterioration hidden by operational change

When capture of events fell to 75% at the time of deterioration, mean detection time rose to {D('step15+asc_down','adjusted_cusum')} days for the delay-adjusted CUSUM, {D('step15+asc_down','maturity_cusum')} for the maturity window and {D('step15+asc_down','complete_cusum')} for complete-case (Figure 3, Supplementary Table S2). Slower labels nearly blinded the delay-adjusted O:E chart, which detected deterioration within a year in {F('step15+slower','adjusted_oe')} of streams instead of {F('step15','adjusted_oe')}. The 43-day maturity CUSUM alarmed earlier under slower labels ({D('step15+slower','maturity_cusum')} days), but it alarmed without deterioration too, so this is not better detection.

No chart detected the feed failure in the readmission model: alarms were raised in {F('feed','maturity_cusum')} to {F('feed','complete_cusum')} of CUSUM streams. Mixing up patients' predictions leaves total observed and expected events in balance.

### Wrong delay models and a longer window

With limits recalculated, ignoring administrative lag or assuming complete recording cost the delay-adjusted CUSUM little ({D('step15','adj_nolag_cusum')} and {D('step15','adj_fullasc_cusum')} days, against {D('step15','adjusted_cusum')}). With the limit taken from the correct model instead, ignoring the lag raised the false-alarm probability to {n(100*E('none')['adj_nolag_cusum']['p365_limit_from_correct_chart'])}% and assuming complete recording lowered it to {n(100*E('none')['adj_fullasc_cusum']['p365_limit_from_correct_chart'])}%.

After seeing the failure under slower labels, we tested a 75-day window, long enough for {pc(cap['15']['nonevent_by_75'])} of recorded non-events even with the longer lag. This analysis was post hoc. Its false-alarm probability was {PF('slower')} with slower labels, {PF('faster')} with faster labels and {PF('vol_up')} with higher volume. Improved event capture still caused false alarms ({PF('asc_up')}). Mean detection time was {PD('step15')} days, twice that of the delay-adjusted CUSUM.

## Discussion

In these simulated streams, a delay-adjusted chart found a 1.5-fold rise in the odds of an outcome about 19 days sooner than a chart that waited for labels to mature. That result agrees with earlier work in surgery [@steinerjones2010] and extends it to machine-learned risk models with incomplete, outcome-dependent labels. It is a confirmation, not a discovery. Two other findings are less familiar.

First, more patients do not shorten the wait for labels. Larger volume made evidence accumulate much faster, but label cost stayed almost constant. A large hospital network that wants faster detection of a 30-day outcome gains more from quicker labels, or from earlier outcomes, than from pooling more sites.

Second, waiting is not automatically the safe choice. A window chosen because 95% of labels arrive within it depends on that remaining true. When non-events are confirmed last, a delay of two extra days removed enough non-events to roughly triple false alarms. The window needs to suit the slowest plausible reporting, not the usual reporting, and in our setting that protection cost about 50 days compared with the delay-adjusted chart.

More generally, matching charts on false alarms, the usual basis of comparison, says little about how they behave when operations change. Each strategy embeds an assumption: complete-case monitoring assumes steady volume and reporting, a maturity window assumes a stable upper limit on delay, and adjustment assumes a known delay distribution. All assume stable capture of events. The last is hard to escape. An improved data feed and a deteriorating model produce the same labels.

### Practical implications

These findings suggest, but do not prove, some steps for monitoring teams. Record when each label arrived, not only its value, and chart the reporting delay and the proportion of patients ever labelled, separately for events and non-events where possible. Before acting on an alarm, check whether volume, turnaround or data sources changed. Recalculate limits after any planned change in outcome capture. For the maturity approach, assess a patient group only when enough of its labels have arrived, not when a fixed number of days has passed. We did not test these steps. Comparing observed with expected events alone is also insufficient, as the undetected feed failure shows; a measure of discrimination or input checks would be needed.

### Limitations

The largest limitation is that everything about time was simulated. The delay, missingness and change values were chosen to be plausible and were not measured in a hospital. The numbers of days should not be transferred to a real service; the directions and mechanisms are more likely to hold, and can be recomputed for local values with the code. Streams were resampled from one pool per model and lacked seasons, weekdays, clustering, repeat patients and gradual staff adaptation, all of which would add variation and probably false alarms. Operational changes were abrupt and permanent. Clinicians did not respond to predictions; treatment prompted by a model alters the outcomes used to judge it, which needs different methods [@fengcmi2022].

The delay-adjusted chart knew the true delay model. In practice it would be estimated, and could be updated when reporting changes, so our results may overstate both its speed and its fragility. We studied only excess events, one CUSUM design and one O:E window. The primary deterioration matched the odds ratio for which the CUSUM was designed, which favours CUSUMs over O:E charts. Missing labels were never recorded; in some systems an unrecorded event is instead filed as a non-event, which we did not simulate. Both datasets are old, public and from the United States, and the readmission model discriminated weakly, although the main results were similar in the stronger mortality model. Our literature search was not a systematic review.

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

## Figure legends

**Figure 1. Detection time divided into evidence time and label cost.** CUSUM charts, readmission model, odds ratio 1.5. Grey: mean detection time with instant labels (oracle). Colour: additional days due to delayed and missing labels. Bars show 95% simulation intervals for the total. Components may not sum exactly because of rounding.

**Figure 2. False alarms when hospital operations change but the model does not deteriorate.** (A) CUSUM charts; (B) rolling 60-day observed:expected charts. Readmission model, 30 patients per day. Dashed line: intended 10%. Dotted line: 20%, the prespecified threshold for a material increase. Open circles: post hoc 75-day window (not run for case mix). Horizontal lines: 95% simulation intervals.

**Figure 3. Deterioration alone and combined with an operational change.** Cumulative percentage of streams in which each CUSUM had alarmed after a sudden 1.5-fold rise in the odds of the outcome: (A) alone; (B) with volume reduced to 0.67; (C) with mean label lag rising from 5 to 15 days; (D) with event capture falling from 90% to 75%. In (C) the maturity-window and delay-adjusted charts also raise false alarms without deterioration (Table 3).
"""
order=[]
def cite(m):
    o=[]
    for k in re.findall(r"@([a-z]+\d{4})",m.group(0)):
        if k not in order: order.append(k)
        o.append(order.index(k)+1)
    return "["+",".join(map(str,sorted(o)))+"]"
T=re.sub(r"\[@[^\]]+\]",cite,T); assert not set(REF)-set(order),set(REF)-set(order)
def fmt(i,r):
    a=r["authors"]; a=", ".join(a[:6])+(", et al" if len(a)>6 else ""); s=f"{i}. {a}. {r['title']}. {r['journal']}. {r['year']}"
    if r["volume"]: s+=f";{r['volume'].replace('Volume ','')}"
    if r["pages"]: s+=f":{r['pages']}"
    d=r["doi_or_arxiv"]; return s+(". "+d if d.startswith("arXiv") else ". doi:"+d)
T=T.replace("@@REFS@@","\n".join(fmt(i+1,REF[k]) for i,k in enumerate(order)))
open(f"{H}/../09_Manuscript/manuscript.md","w").write(T)
ab=re.sub(r"[*#]","",T.split("## Abstract")[1].split("## Introduction")[0]); bd=T.split("## Introduction")[1].split("## Data and code")[0]
print("abstract",len(ab.split()),"body",len(bd.split()))

# supplement
def f(e,k,m=1): return f"{n(m*e[k])} ({n(m*e[k+'_ci'][0])} to {n(m*e[k+'_ci'][1])})"
ST=("oracle","complete","maturity","adjusted"); hd="| Scenario | Chart | Oracle | Complete-case | Maturity window | Delay-adjusted |\n|---|---|---|---|---|---|\n"; ch=("cusum","oe")
ben=("none","casemix","vol_up","vol_down","faster","slower","asc_up","asc_down"); bad=("step15","step125","step20","gradual","prevalence","feed","step15+vol_down","step15+slower","step15+asc_down")
S="# Supplementary tables\n\nScenario codes: casemix, sicker patients; vol_up/vol_down, volume x1.5/x0.67; faster/slower, mean lag 1/15 days; asc_up/asc_down, event capture 100%/75%; step15 etc., odds ratio 1.5; feed, half of predictions swapped. 95% simulation intervals in brackets.\n\n**Table S1. False-alarm probability within 365 days (%), ICU mortality model, 10 patients per day, events recorded first.**\n\n"+hd
S+="\n".join("| "+x+" | "+c+" | "+" | ".join(f(E(x,ds="icu",v=10)[f"{k}_{c}"],"p365",100) for k in ST)+" |" for x in ben for c in ch)
S+="\n\n**Table S2. Deterioration alarmed within 90 days (%) and median days to alarm, 30 patients per day, readmission model, events recorded first.**\n\n"+hd
S+="\n".join("| "+x+" | "+c+" | "+" | ".join(f(E(x)[f"{k}_{c}"],"p90",100)+"; median "+n(E(x)[f"{k}_{c}"]["median"],0) for k in ST)+" |" for x in bad for c in ch)
S+="\n\nA median of 365 means that at least half of streams never alarmed.\n\n**Table S3 (post hoc). False-alarm probability (%) by new mean label lag, no deterioration.** Baseline mean lag is 5 days.\n\n| Mean lag | Chart | Oracle | Complete-case | Maturity window (43 d) | Delay-adjusted | Non-events / events captured by day 43 |\n|---|---|---|---|---|---|---|\n"
for l in ("7","10","15"):
    for c in ch: S+=f"| {l} | {c} | "+" | ".join(n(100*(DO["p365"][l][f"{k}_{c}"] if l in DO["p365"] else E("slower")[f"{k}_{c}"]["p365"])) for k in ST)+f" | {pc(cap[l]['nonevent'])} / {pc(cap[l]['event'])} |\n"
open(f"{H}/../10_Supplement/supplementary_tables.md","w").write(S)
