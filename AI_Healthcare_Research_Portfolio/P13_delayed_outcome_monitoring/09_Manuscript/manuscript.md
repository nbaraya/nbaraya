# How long can a clinical risk model deteriorate unnoticed when outcomes arrive late? A simulation study of delayed and incomplete labels

**Naman Baraya**
Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA
Correspondence: [AUTHOR TO CONFIRM]

**Alternative titles:** (1) Monitoring clinical AI when outcomes arrive late: what speed costs in robustness. (2) Alarm limits for clinical AI depend on how outcomes are recorded.

**Keywords:** clinical prediction models; model monitoring; calibration drift; reporting delay; statistical process control; simulation

## Abstract

**Background.** Hospitals check deployed risk models against outcomes, but outcomes arrive late and some never arrive. Using partial follow-up detects deterioration sooner than waiting. What this costs when hospital operations change is unclear.

**Methods.** We trained readmission (69,973 patients) and intensive care mortality (8,000 patients) models on public data and resampled held-out patients into simulated streams. All dates, delays, missing labels and deterioration were simulated. Cumulative sum (CUSUM) charts used labels received so far (complete-case), a 43-day maturity window, or a delay-adjusted likelihood. Limits gave 10% yearly false-alarm probability under stable operation. The primary outcome was mean time to detect a 1.5-fold rise in outcome odds.

**Results.** At 30 patients per day, detection took 68.0 days with the maturity window and 49.4 with delay adjustment (difference 18.6, 95% CI 17.7 to 19.4), against 24.0 with instant labels. Higher volume shortened evidence accumulation but not the wait for labels. Without deterioration, slower labels caused false alarms in 100% of maturity-window and 38.6% of delay-adjusted streams, higher volume in 31.8% of complete-case streams, and better event capture in 50.4% to 58.1% across all three. In post hoc analyses, learning the delay from recorded dates did not prevent false alarms under slower labels (41.3%); a 75-day window did (12.1%), but detection took 99.2 days.

**Conclusions.** In these simulations, false-alarm rates matched under stable reporting diverged when reporting changed. Reporting speed and completeness should be monitored alongside the model.

## Introduction

A hospital that deploys a risk model needs to know when the model stops being right. Calibration, the agreement between predicted and observed risk, can worsen over years even when a model still ranks patients well [1]. Continual monitoring is therefore widely recommended [2], although a recent review found that the design of monitoring systems is seldom justified by how well they perform [3].

Most methods for detecting calibration drift start when the outcome is known [4, 5]. In practice there is a gap. A readmission is recorded on the day the patient returns, but the absence of a readmission is only certain after 30 days. A death outside hospital may appear months later, through a registry, or never. During this gap a team has three options: analyse the labels it has, wait until nearly all labels are in, or model the delay.

Parts of this problem are solved. Risk-adjusted cumulative sum (CUSUM) charts are established for surgical and hospital outcomes [6, 7]. Time-to-event versions use partial follow-up [8, 9]. Steiner and Jones compared charts with the same false-alarm behaviour in a cardiac surgery example: charts that updated continuously signalled a doubling of the odds of death after a median of 56 to 62 days, against 77 days for a chart that waited 30 days for each patient [10]. Outbreak surveillance has similar corrections for reporting delay [11, 12], and online advertising has models for delayed conversions [13]. Recent preprints show that immature labels can be mistaken for drift [14], that delay corrections can mislead comparisons of two models [15], that delayed labels bias stream metrics [16], and that monitoring without labels cannot see a change confined to the outcome [17].

These comparisons mostly set and test the alarm limit under one stable reporting process. Hospitals are not stable. Admissions rise, a coding backlog develops, or a new data feed captures events that used to be missed. None of these means the model has deteriorated, but each changes which labels have arrived.

We asked three questions. How long does deterioration go undetected under each strategy when false alarms are matched? How much of that time is spent waiting for labels, rather than accumulating evidence? And what happens to each strategy when hospital operations change and the model does not?

## Methods

### Design

This is a simulation study built on real patients and real model predictions, reported with reference to published guidance for simulation studies [18]. The scenarios, primary outcome and primary contrast were fixed in a version-controlled internal protocol before any stream was simulated. The protocol was not publicly registered. Later additions are listed in it with dates: three post hoc analyses, identified below, and a note that one planned misspecified chart is algebraically identical to a chart already included.

### Patients and models

For readmission we used the first recorded encounter of each patient in the Diabetes 130-US hospitals dataset [19], excluding discharges to hospice and deaths. The outcome was readmission within 30 days. For intensive care mortality we used sets a and b of the PhysioNet/Computing in Cardiology Challenge 2012, distributed by PhysioNet [20], with predictors from the first 48 hours. Gradient-boosted trees with fixed settings were trained and then recalibrated on separate patients (Table 1). The remaining patients formed the held-out pool. The models were then frozen.

### Simulated streams

Neither dataset contains usable calendar dates, and record numbers are not chronological. We therefore built artificial streams. Each day a Poisson number of patients was drawn with replacement from the held-out pool, with their real prediction and real outcome. The main setting was 30 patients per day for readmission. After 150 days of stable operation, a change was introduced and alarms were read for 365 days. The stream, not the patient, is the independent unit.

**Label delay.** In the main setting an event was recorded 1 to 30 days after prediction plus an administrative lag (mean 5 days, SD 4), and a non-event 30 days after prediction plus the same type of lag. Ten percent of events and 5% of non-events were never recorded. Two alternatives gave both outcomes the same delay, or reported events later than non-events. These values are assumptions, not estimates.

**Deterioration.** The primary scenario was a sudden 1.5-fold increase in the true odds of the outcome for every patient, with predictions unchanged. We created it by converting real non-events into events with the required probability. Other scenarios were odds ratios of 1.25 and 2.0, a gradual rise over 120 days, a prevalence shift, and a feed failure in which half of patients received another patient's prediction.

**Changes without deterioration.** These were a sicker case mix, volume multiplied by 1.5 or 0.67, faster or slower labels (mean lag 1 or 15 days), and better or worse capture of events (100% or 75%).

### Monitoring strategies

Each strategy was run as a CUSUM designed for an odds ratio of 1.5 and as a rolling 60-day ratio of observed to expected events (O:E). Both looked only for excess events.

- *Oracle:* every outcome is known at once. This is unattainable and shows how long the evidence itself takes to accumulate.
- *Complete-case:* the CUSUM scores each patient on the day the label arrives. The O:E uses labelled patients among those predicted in the last 60 days.
- *Maturity window:* patients are assessed a fixed time after prediction, using labels received by then. The window was the shortest by which at least 95% of eventually recorded labels had arrived for both outcomes: 43 days in the main setting, 36 with equal delays and 75 with late events.
- *Delay-adjusted:* a patient still waiting contributes partial information, because each day without a recorded event makes an event less likely. The CUSUM used the full likelihood of what had been recorded, given the assumed delays and missingness. The O:E compared events so far with the number expected to have been recorded by then.

### Matching false alarms

Each chart's limit was set so that 10% of 4,000 no-change streams alarmed within the 365 monitored days, under the same volume and label process. An independent 2,000 streams checked it. Limits were then held fixed.

### Outcomes and analysis

The primary outcome was mean detection time, with undetected streams counted as 365 days. The primary contrast was the maturity-window CUSUM minus the delay-adjusted CUSUM in the main setting, paired by stream. We prespecified 7 days as the smallest meaningful difference. The *label cost* of a strategy is its mean detection time minus that of the oracle. For changes without deterioration we report the probability of a false alarm within 365 days and call 20%, twice the nominal value, a material increase.

Scenarios used 2,000 streams. With the standard deviation of paired differences assumed in the protocol (25 days), the Monte Carlo standard error is about 0.6 days. Intervals are percentile bootstrap intervals (1,000 resamples of both the limit-setting and test streams). They describe simulation error, not uncertainty about real hospitals. Only the primary contrast was confirmatory. We also tested charts given a wrong delay model, false-alarm probabilities of 5% and 20%, and five further divisions of the data with models retrained.

A separately written program reimplemented the monitors patient by patient and recomputed the main results. An AI system wrote both programs.

## Results

### Models and false-alarm matching

The readmission model discriminated modestly (area under the receiver operating characteristic curve 0.64) and the mortality model well (0.86); both were close to calibrated (Table 1). In independent no-change streams, false-alarm probabilities in the main setting were 9.7% to 11.4% for the four CUSUMs and 9.8% to 11.3% for the four O:E charts, close to the intended 10%.

### Time to detection

In the primary scenario the maturity-window CUSUM detected deterioration after a mean of 68.0 (95% CI 67.0 to 69.0) days and the delay-adjusted CUSUM after 49.4 (95% CI 48.5 to 50.4) days. The difference was 18.6 days (95% CI 17.7 to 19.4), beyond the 7-day margin (Table 2). It was similar with yearly false-alarm probabilities of 5% (18.3 days) and 20% (18.8 days), and ranged from 18.4 to 19.2 days across six data divisions. In the mortality model at 10 patients per day it was 16.8 days (95% CI 14.9 to 18.4), with a range of 16.8 to 20.7 days across divisions.

The complete-case CUSUM was almost as fast as the delay-adjusted CUSUM (51.4 days; difference 2.0 days, 95% CI 1.2 to 2.7). This has a simple explanation. If the delay and the chance of recording are the same for events and non-events, a waiting patient carries no information and the two charts are identical. When they differ but remain stable, much of the resulting bias is absorbed when the limit is set. The gap was larger when events were reported late (9.0 days, 95% CI 7.9 to 10.0) and for a small deterioration (20.7 days, 95% CI 17.1 to 23.7).

Adjustment was not always faster. With late-reported events, the adjusted O:E chart was slower than the maturity-window O:E chart by 4.0 days (95% CI 0.5 to 7.6), probably because few recent events had been recorded and the ratio was unstable.

### Evidence time and label cost

The oracle needed 54.5, 24.0 and 9.1 days at 10, 30 and 100 patients per day (Figure 1). Label cost hardly moved: 27.6, 25.5 and 24.6 days for the delay-adjusted CUSUM and 47.0, 44.0 and 43.4 for the maturity window, about the length of the window. Labels therefore accounted for 34% of the adjusted chart's detection time at the smallest volume and 73% at the largest.

### Operational changes without deterioration

No strategy was robust to every change (Table 3, Figure 2).

**Slower labels.** When mean administrative lag rose from 5 to 15 days, the 43-day maturity-window CUSUM raised a false alarm in all 2,000 streams. The delay-adjusted CUSUM did so in 38.6% and the complete-case CUSUM in 17.5%. The maturity window failed because non-events are confirmed last. With the longer lag, 56% of recorded non-events but 83% of recorded events arrived by day 43, compared with 96% and 99% before. The labelled patients therefore appeared to have too many events. A tripled lag was not required. In a post hoc analysis, a mean lag of 7 days gave a false-alarm probability of 33.6% for this chart, against 9.7% for the delay-adjusted CUSUM; 10 days gave 92.5% and 13.5% (Supplementary Table S3). With equal delays for both outcomes, slower labels had no such effect on this chart (9.0%).

**Volume.** A 50% rise in volume produced false alarms in 31.8% of complete-case CUSUM streams, because the events of the additional patients arrived before their non-events. The delay-adjusted (11.7%) and maturity-window (11.4%) CUSUMs were unaffected. When events were reported late the direction reversed: a fall in volume caused the false alarms (30.9%). O:E charts also alarmed more when volume fell, but so did the oracle (28.0%). That reflects a noisier ratio in a smaller sample, not delay.

**Event capture.** When capture of events improved from 90% to 100%, all three label-based CUSUMs gave false alarms in 50.4% to 58.1% of streams, and the O:E charts in 56.8% to 71.6%. No strategy can separate better recording from more events using labels alone.

**Faster labels.** We had predicted that faster labels would mislead the delay-adjusted charts. This was true for the O:E chart (63.3%) but not for the CUSUM (11.6%).

In the mortality model at 10 patients per day the pattern was similar, with a smaller effect of higher volume (Supplementary Table S1). There, a sicker case mix also raised the oracle CUSUM's false-alarm probability to 26.9%, which reflects small calibration errors among high-risk patients in the pool rather than delay.

### Deterioration hidden by operational change

When capture of events fell to 75% at the time of deterioration, mean detection time rose to 99.1 days for the delay-adjusted CUSUM, 132.2 for the maturity window and 133.5 for complete-case (Figure 3, Supplementary Table S2). Slower labels nearly blinded the delay-adjusted O:E chart, which detected deterioration within a year in 39.5% of streams instead of 100.0%. The 43-day maturity CUSUM alarmed earlier under slower labels (56.5 days), but it alarmed without deterioration too, so this is not better detection.

No chart detected the feed failure in the readmission model: alarms were raised in 9.9% to 10.7% of CUSUM streams. Mixing up patients' predictions leaves total observed and expected events in balance.

### Wrong delay models

With limits recalculated, ignoring administrative lag or assuming complete recording cost the delay-adjusted CUSUM little (51.2 and 50.2 days, against 49.4). With the limit taken from the correct model instead, ignoring the lag raised the false-alarm probability to 21.4% and assuming complete recording lowered it to 2.6%.

### Two possible remedies

Both analyses in this section were post hoc.

**Learning the delay.** The delay-adjusted charts above assumed a fixed delay distribution. We tested a version that estimates it each day from the arrival dates of the last 60 days, separately for events and non-events, with the standard correction for recent patients whose labels have not had time to arrive. The window length was fixed in writing beforehand and no other was tried; 1,000 streams were used per setting. In stable operation it cost little: mean detection time was 52.1 days, 2.6 days (95% CI 1.9 to 3.5) longer than with the delay known. It did not solve the problem of slower labels (Table 4). The CUSUM gave false alarms in 41.3% (95% CI 37.2 to 46.8) of streams, compared with 39.0% for the fixed version. The reason is timing. Non-events are not confirmed for at least 30 days, so a slowdown in their labels cannot be seen, let alone learned, before then. Sixty days after the slowdown the estimated share of non-events arriving by day 43 was still 90%, against a true 56%, and it took about 120 days to converge. Most of the false alarms came earlier: 20.1% of streams had alarmed by day 60 and 33.4% by day 90.

Learning helped the O:E chart more. With faster labels its false alarms fell from 62.6% to 12.4%. With slower labels and real deterioration, mean detection time fell from 301.3 to 80.2 days, although without deterioration its false alarms rose from 0.7% to 32.7%. Learning made little difference when event capture improved (53.3% for the CUSUM). It could not have: the share of events that is never recorded cannot be estimated from labels alone, because missing events look the same as events that did not happen.

**A longer window.** After seeing the failure under slower labels, we tested a 75-day window, long enough for 97% of recorded non-events even with the longer lag. Its CUSUM false-alarm probability was 12.1% with slower labels, 9.8% with faster labels and 10.3% with higher volume. Improved event capture still caused false alarms (47.4%). Mean detection time was 99.2 days, twice that of the delay-adjusted CUSUM.

## Discussion

In these simulated streams, a delay-adjusted chart found a 1.5-fold rise in the odds of an outcome about 19 days sooner than a chart that waited for labels to mature. That result agrees with earlier work in surgery [10] and extends it to machine-learned risk models with incomplete, outcome-dependent labels. It is a confirmation, not a discovery. Two other findings are less familiar.

First, more patients did not shorten the wait for labels. Larger volume made evidence accumulate much faster, but label cost stayed almost constant. A large hospital network that wants faster detection of a 30-day outcome gains more from quicker labels, or from earlier outcomes, than from pooling more sites.

Second, waiting is not automatically the safe choice. A window chosen because 95% of labels arrive within it depends on that remaining true. When non-events are confirmed last, a delay of two extra days removed enough non-events to roughly triple false alarms. The window needs to suit the slowest plausible reporting, not the usual reporting, and in our setting that protection cost about 50 days compared with the delay-adjusted chart.

More generally, matching charts on false alarms, the usual basis of comparison, says little about how they behave when operations change. Each strategy embeds an assumption: complete-case monitoring assumes steady volume and reporting, a maturity window assumes a stable upper limit on delay, and adjustment assumes a known delay distribution. Learning the delay from recent dates weakens that last assumption but does not remove it, because a slowdown can only be learned after the slower labels arrive, and by then the alarm may have sounded. All assume stable capture of events. The last is hard to escape. An improved data feed and a deteriorating model produce the same labels.

### Practical implications

These findings suggest, but do not prove, some steps for monitoring teams. Record when each label arrived, not only its value, and chart the reporting delay and the proportion of patients ever labelled, separately for events and non-events where possible. Before acting on an alarm, check whether volume, turnaround or data sources changed. When a change in turnaround is planned or detected, pausing or re-basing the chart may be safer than letting it adapt by itself. Recalculate limits after any planned change in outcome capture. For the maturity approach, assess a patient group only when enough of its labels have arrived, not when a fixed number of days has passed. We did not test these steps. Comparing observed with expected events alone is also insufficient, as the undetected feed failure shows; a measure of discrimination or input checks would be needed.

### Limitations

The largest limitation is that everything about time was simulated. The delay, missingness and change values were chosen to be plausible and were not measured in a hospital. The numbers of days should not be transferred to a real service; the directions and mechanisms are more likely to hold, and can be recomputed for local values with the code. Streams were resampled from one pool per model and lacked seasons, weekdays, clustering, repeat patients and gradual staff adaptation, all of which would add variation and probably false alarms. Operational changes were abrupt and permanent. Clinicians did not respond to predictions; treatment prompted by a model alters the outcomes used to judge it, which needs different methods [21].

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

1. Davis SE, Lasko TA, Chen G, Siew ED, Matheny ME. Calibration drift in regression and machine learning models for acute kidney injury. Journal of the American Medical Informatics Association. 2017;24:1052-1061. doi:10.1093/jamia/ocx030
2. Feng J, Phillips RV, Malenica I, Bishara A, Hubbard AE, Celi LA, et al. Clinical artificial intelligence quality improvement: towards continual monitoring and updating of AI algorithms in healthcare. npj Digital Medicine. 2022;5:66. doi:10.1038/s41746-022-00611-y
3. Feng J, Xia F, Singh K, Pirracchio R. Not All Clinical AI Monitoring Systems Are Created Equal: Review and Recommendations. NEJM AI. 2025;2. doi:10.1056/aira2400657
4. Davis SE, Greevy RA, Lasko TA, Walsh CG, Matheny ME. Detection of calibration drift in clinical prediction models to inform model updating. Journal of Biomedical Informatics. 2020;112:103611. doi:10.1016/j.jbi.2020.103611
5. Franck CT, Driscoll AR, Szajnfarber Z, Woodall WH. Monitoring the calibration of probability forecasts with an application to concept drift detection involving image classification. arXiv preprint. 2025. arXiv:2510.25573
6. Steiner SH, Cook RJ, Farewell VT, Treasure T. Monitoring surgical performance using risk-adjusted cumulative sum charts. Biostatistics. 2000;1:441-452. doi:10.1093/biostatistics/1.4.441
7. Rasmussen TB, Pilgaard Ulrichsen S, Nørgaard M. Use of risk-adjusted CUSUM charts to monitor 30-day mortality in Danish hospitals. Clinical Epidemiology. 2018;10:445-456. doi:10.2147/clep.s157162
8. Biswas P, Kalbfleisch JD. A risk‐adjusted CUSUM in continuous time based on the Cox model. Statistics in Medicine. 2008;27:3382-3406. doi:10.1002/sim.3216
9. Gandy A, Kvaløy JT, Bottle A, Zhou F. Risk-adjusted monitoring of time to event. Biometrika. 2010;97:375-388. doi:10.1093/biomet/asq004
10. Steiner SH, Jones M. Risk‐adjusted survival time monitoring with an updating exponentially weighted moving average (EWMA) control chart. Statistics in Medicine. 2010;29:444-454. doi:10.1002/sim.3788
11. Noufaily A, Farrington P, Garthwaite P, Enki DG, Andrews N, Charlett A. Detection of Infectious Disease Outbreaks From Laboratory Data With Reporting Delays. Journal of the American Statistical Association. 2016;111:488-499. doi:10.1080/01621459.2015.1119047
12. Salmon M, Schumacher D, Stark K, Höhle M. Bayesian outbreak detection in the presence of reporting delays. Biometrical Journal. 2015;57:1051-1067. doi:10.1002/bimj.201400159
13. Chapelle O. Modeling delayed feedback in display advertising. Proceedings of the 20th ACM SIGKDD international conference on Knowledge discovery and data mining. 2014:1097-1105. doi:10.1145/2623330.2623634
14. Yin AO, Amoaba K, Salifu Z, Ihlamur Y, Alican F, Griffin B. Drift or Immaturity? Correcting for Maturity Matters; Learning a Young Cohort's Own Speed Rarely Helps. arXiv preprint. 2026. arXiv:2611.34991
15. Dong Z. When Early Offline Evaluation Rejects Better Conversion Models. arXiv preprint. 2026. arXiv:2612.13650
16. Prati RC, de Faria ER. A Temporal Algebraic Framework for Data Stream Evaluation Under Delayed Labels and Distribution Shifts. arXiv preprint. 2026. arXiv:2611.21914
17. Solozobov O. Evidence Sufficiency Under Delayed Ground Truth: Proxy Monitoring for Risk Decision Systems. arXiv preprint. 2026. arXiv:2604.15740
18. Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Statistics in Medicine. 2019;38:2074-2102. doi:10.1002/sim.8086
19. Strack B, DeShazo JP, Gennings C, Olmo JL, Ventura S, Cios KJ, et al. Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records. BioMed Research International. 2014;2014:1-11. doi:10.1155/2014/781670
20. Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PC, Mark RG, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101:e215-e220. doi:10.1161/01.cir.101.23.e215
21. Feng J, Gossmann A, Pennello G, Petrick N, Sahiner B, Pirracchio R. Monitoring machine learning (ML)-based risk prediction algorithms in the presence of confounding medical interventions. arXiv preprint. 2022. arXiv:2211.09781

## Tables

**Table 1. Data and models (main data division).**

| | Readmission within 30 days | In-hospital death, ICU |
|--------------------|----------|----------|
| Source records | 101,766 | 8,000 |
| Eligible patients | 69,973 | 8,000 |
| Training / calibration | 34,986 / 13,995 | 2,800 / 1,200 |
| Held-out pool (events) | 20,992 (1,925) | 4,000 (568) |
| Event rate, % | 9.2 | 14.2 |
| AUROC | 0.64 | 0.86 |
| Observed:expected | 1.04 | 1.06 |
| Calibration slope | 0.88 | 1.04 |

AUROC, area under the receiver operating characteristic curve.

**Table 2. Mean days to detection.** Unless stated, readmission model, 30 patients per day, events recorded first, odds ratio 1.5. Undetected streams count as 365 days; 2,000 streams per row.

| Setting | Oracle | Complete-case | Maturity window | Delay-adjusted | Maturity minus adjusted (95% CI) |
|--------------------|----------|----------|----------|----------|----------|
| **CUSUM** | | | | | |
| Readmission, 10/day | 54.5 | 85.0 | 101.5 | 82.1 | 19.4 (17.7 to 20.7) |
| **Readmission, 30/day (primary)** | 24.0 | 51.4 | 68.0 | 49.4 | 18.6 (17.7 to 19.4) |
| Readmission, 100/day | 9.1 | 35.8 | 52.5 | 33.7 | 18.9 (18.5 to 19.4) |
| Same delay for both outcomes | 23.7 | 49.2 | 62.2 | 47.8 | 14.4 (13.6 to 15.1) |
| Events reported late | 23.6 | 80.2 | 101.1 | 71.2 | 29.9 (28.6 to 31.0) |
| Odds ratio 1.25 | 72.6 | 121.3 | 123.0 | 100.6 | 22.4 (18.8 to 25.3) |
| Odds ratio 2.0 | 10.1 | 33.7 | 53.2 | 33.4 | 19.8 (19.4 to 20.2) |
| Gradual rise over 120 days | 89.7 | 116.9 | 134.3 | 112.6 | 21.8 (20.2 to 23.7) |
| Prevalence shift | 22.1 | 48.7 | 66.4 | 47.8 | 18.6 (17.8 to 19.4) |
| ICU mortality, 10/day | 56.3 | 85.9 | 101.6 | 84.8 | 16.8 (14.9 to 18.4) |
| ICU mortality, 30/day | 24.5 | 52.2 | 68.0 | 50.9 | 17.1 (16.5 to 18.1) |
| **Rolling 60-day O:E** | | | | | |
| Readmission, 30/day | 31.3 | 51.8 | 75.5 | 49.4 | 26.1 (25.3 to 26.8) |
| Events reported late | 31.4 | 93.0 | 106.4 | 110.4 | −4.0 (−7.6 to −0.5) |
| ICU mortality, 10/day | 61.1 | 105.7 | 107.1 | 98.3 | 8.8 (5.5 to 12.7) |

**Table 3. False-alarm probability within 365 days (%) after changes without deterioration.** Readmission model, 30 patients per day, events recorded first. The first five result columns are CUSUM charts. Limits were set for 10% under stable operation. Confidence intervals are in 08_Tables/table3_false_alarm_probability.csv.

| Change, no deterioration | Oracle | Complete-case | Maturity 43 d | Delay-adjusted | Maturity 75 d (post hoc) | O:E complete-case | O:E maturity 43 d | O:E delay-adjusted |
|----------------------------|----------|----------|----------|----------|----------|----------|----------|----------|
| None (independent check) | 9.7 | 9.7 | 11.4 | 9.7 | 10.7 | 10.2 | 9.8 | 10.8 |
| Sicker case mix | 5.3 | 8.6 | 6.9 | 6.5 | not run | 2.7 | 4.0 | 3.2 |
| Volume ×1.5 | 11.4 | 31.8 | 11.4 | 11.7 | 10.3 | 11.3 | 3.2 | 2.1 |
| Volume ×0.67 | 7.6 | 6.6 | 7.1 | 6.8 | 7.8 | 30.2 | 24.9 | 30.5 |
| Labels faster, lag 5→1 d | 8.5 | 11.8 | 4.5 | 11.6 | 9.8 | 3.6 | 3.8 | 63.3 |
| Labels slower, lag 5→15 d | 9.8 | 17.5 | 100.0 | 38.6 | 12.1 | 97.8 | 100.0 | 0.5 |
| Event capture 90→100% | 9.7 | 50.4 | 58.1 | 54.4 | 47.4 | 56.8 | 67.3 | 71.6 |
| Event capture 90→75% | 9.4 | 1.2 | 1.7 | 0.9 | 2.4 | 0.5 | 1.8 | 0.7 |

**Table 4. Known and learned label delay (post hoc).** False-alarm probability within 365 days (%) and mean days to detection. Readmission model, 30 patients per day, events recorded first, 1,000 streams per row; limits from 2,000 streams. "Known" means the delay distribution before the change.

| Setting | CUSUM, known delay | CUSUM, learned delay | O:E, known delay | O:E, learned delay |
|--------------------|----------|----------|----------|----------|
| No change | 9.8 | 9.1 | 9.8 | 9.4 |
| Labels slower, lag 5→15 d | 39.0 | 41.3 | 0.7 | 32.7 |
| Labels faster, lag 5→1 d | 12.3 | 10.2 | 62.6 | 12.4 |
| Volume ×1.5 | 12.3 | 12.4 | 1.5 | 1.6 |
| Volume ×0.67 | 7.1 | 5.6 | 29.0 | 30.7 |
| Event capture 90→100% | 56.0 | 53.3 | 72.1 | 70.9 |
| Event capture 90→75% | 1.3 | 1.5 | 0.8 | 0.6 |
| *Mean days to detection* | | | | |
| Odds ratio 1.5 | 49.5 | 52.1 | 49.9 | 50.6 |
| Odds ratio 1.5 with slower labels | 51.1 | 50.7 | 301.3 | 80.2 |

## Figure legends

![**Figure 1. Detection time divided into evidence time and label cost.** CUSUM charts, readmission model, odds ratio 1.5. Grey: mean detection time with instant labels (oracle). Colour: additional days due to delayed and missing labels. Bars show 95% simulation intervals for the total. Components may not sum exactly because of rounding.](../07_Figures/figure1_decomposition.png)

![**Figure 2. False alarms when hospital operations change but the model does not deteriorate.** (A) CUSUM charts; (B) rolling 60-day observed:expected charts. Readmission model, 30 patients per day. Dashed line: intended 10%. Dotted line: 20%, the prespecified threshold for a material increase. Open circles: post hoc 75-day window (not run for case mix). Horizontal lines: 95% simulation intervals.](../07_Figures/figure2_benign_changes.png)

![**Figure 3. Deterioration alone and combined with an operational change.** Cumulative percentage of streams in which each CUSUM had alarmed after a sudden 1.5-fold rise in the odds of the outcome: (A) alone; (B) with volume reduced to 0.67; (C) with mean label lag rising from 5 to 15 days; (D) with event capture falling from 90% to 75%. In (C) the maturity-window and delay-adjusted charts also raise false alarms without deterioration (Table 3).](../07_Figures/figure3_masking.png)
