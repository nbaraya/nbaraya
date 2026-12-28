---
title: "Discarding poor-quality wrist PPG makes heart-rate readings more accurate and session averages less representative"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Selection error from signal-quality filtering of wrist photoplethysmography: a reanalysis of two open datasets. (2) What is lost when poor-quality wearable heart-rate data are removed?

**Keywords:** photoplethysmography; wearable devices; heart rate; signal quality; missing data; selection bias

## Abstract

**Background.** Poor-quality wrist photoplethysmography (PPG) is usually discarded, and accuracy is reported for what remains. We asked whether the remaining data still represent the person's session.

**Methods.** We reanalysed two open datasets with simultaneous ECG: 15 people during about 2.5 hours of daily activities each, and 8 people during exercise. In 8-second windows we estimated heart rate and kept the best half by a published quality index. We split the error in each person's session mean into selection error (ECG only: retained minus all windows) and measurement error (PPG minus ECG in retained windows). The primary outcome was absolute total error compared with random deletion of equally many windows.

**Results.** During daily activities, filtering cut the mean error per window from {{results:dalia/primary/mae_all/mean|f1}} to {{results:dalia/primary/mae/mean|f1}} beats per minute (bpm). It did not clearly improve the session mean: absolute error changed by {{results:dalia/primary/primary/mean|s1}} bpm relative to random deletion (95% CI {{results:dalia/primary/primary/ci|s1}}). Selection error was {{results:dalia/primary/S/mean|s1}} bpm ({{results:dalia/primary/S/ci|s1}}) and negative in all 15 people, offsetting most of the gain in measurement. Sitting windows were kept {{results:dalia/activity/template/sitting/kept/mean|p0}}% of the time and stair-climbing windows {{results:dalia/activity/template/stairs/kept/mean|p0}}%. Weighting retained windows by the session's acceleration levels reduced average absolute selection error from {{results:dalia/primary/absS|f1}} to {{results:dalia/primary/remedy_accel/absS|f1}} bpm. In the exercise data, heart-rate estimation largely failed and results were inconclusive.

**Conclusions.** In this small sample, quality filtering removed active, high-heart-rate periods. Accuracy in retained data should be reported with coverage by activity or movement, and session averages should be reweighted or qualified.

## Introduction

Wrist-worn devices measure heart rate with light. The photoplethysmogram (PPG) follows the pulse well at rest and poorly when the arm moves; in one comparison of wearables, error was on average 30% higher during activity than at rest [@bent]. The usual response is to score the quality of each short segment and discard the poor ones. Many quality indices exist, based on the shape of the pulse, its regularity or the distribution of the signal [@orphanidou; @elgendi16; @li; @moscato], and discarding low-scoring segments does make the remaining heart rates more accurate [@clinical; @letter].

That accuracy describes the segments that were kept. Someone using the device often wants to know something else: the person's average heart rate over the day, the peak, or how long it was raised. If the discarded segments come mostly from walking, climbing stairs and cycling, the average of what remains is too low even if every retained reading is perfect. In statistical terms the data are not missing at random [@rubin], and no improvement in accuracy per reading can reveal it.

Gaps in wearable heart-rate data have been described [@gaps], and their effects on heart-rate variability have been studied by deleting or simulating missing beats [@hrvmiss; @hrvwatch; @dataloss]. A recent letter compared quality checks by accuracy and by the share of the recording kept [@letter], using one of the datasets we use here. We found no study that measured how far quality filtering itself shifts a person's average heart rate. Doing so requires a complete reference: an ECG that continues to record while the PPG is unusable.

Two open datasets provide this. We separated the error in a person's session average into a part due to which windows were kept and a part due to misreading the windows that were kept, and compared filtering with deleting the same number of windows at random.

## Methods

### Data

*Daily activity.* PPG-DaLiA contains wrist PPG and acceleration (Empatica E4) and chest ECG from 15 people (seven men, eight women, mean age 31 years) who sat, climbed stairs, played table soccer, cycled, drove, had lunch, walked and worked at a desk, with periods of transition between them [@reiss]. Recordings lasted about 2.5 hours, or 1.5 hours for one person after a hardware fault. The dataset's authors aligned the devices and supply ECG heart rates from manually checked beats.

*Exercise.* Wrist PPG During Exercise contains recordings from eight people who walked, ran or cycled indoors, usually for 4 to 10 minutes each, with chest ECG and hand-identified beats [@jarchi; @physionet]. We joined each person's one to three records and treated them as one session. The two datasets were analysed separately and never pooled.

### Windows and heart rate

We divided each recording into 8-second windows. The convention is to start a new window every 2 seconds, so that neighbours share data. Our main analysis used non-overlapping windows ({{results:dalia/windows|i}} in the daily-activity data and {{results:wrist/windows|i}} in the exercise data) and overlapping windows were a sensitivity analysis. The reference was the mean instantaneous ECG heart rate in the same window.

The primary PPG estimate was the highest peak, between 40 and 190 bpm, in the PPG frequency spectrum after subtracting the acceleration spectrum. Both were scaled to their maximum, and the acceleration was weighted by the amount of movement. This follows the principle of earlier methods [@spama] in a form simple enough to check, and it treats each window independently. Three alternatives were the spectral peak without motion correction, a path-tracking method that favours gradual changes in heart rate across the recording, and detection of individual beats [@elgendi13].

### Quality filtering

The primary quality index was template correlation: the average correlation of each pulse in a window with the window's mean pulse, combined with rules that reject implausible rhythms [@orphanidou]. It was designed to decide whether a reliable heart rate can be obtained. Alternatives were the skewness of the signal [@elgendi16], spectral purity (the share of power near the main peak) and low acceleration. We could not use the perfusion index because the Empatica signal has no steady component. As a benchmark, an "oracle" index discarded the windows with the largest true error, which only a perfect detector of errors could do.

Within each person we kept the best 100% to 20% of windows, in steps of 10 points. The primary level was 50%. We also applied the index's published cut-off to everyone.

### Errors and outcomes

For each person:

- *selection error* = mean ECG heart rate in retained windows minus mean ECG heart rate in all windows;
- *measurement error* = mean PPG heart rate minus mean ECG heart rate, in retained windows;
- *total error* = their sum, which is the PPG average a user would see minus the true session average.

Selection error does not depend on the PPG heart-rate method at all. The primary outcome was the absolute total error after filtering minus the average absolute total error over 2,000 random deletions of the same number of windows. Negative values favour filtering. The main secondary outcome was selection error, whose expected value is zero under random deletion. We considered a 3 bpm shift in a session mean meaningful; this is our judgement and not a standard.

Because poor windows come in runs, we also compared selection error with that obtained by shifting each person's actual pattern of gaps to every other position in their session. Other outcomes were mean absolute error in retained windows, peak heart rate, share of time at or above 100 bpm, retention by activity, and the division of selection error into a change in the mix of activities and a change within activities.

We tested two remedies. Retained windows were weighted so that activities, or five equal bands of the person's own acceleration, had the same share as in the full session. Acceleration is recorded even when PPG is unusable, so the second needs no activity labels.

### Statistical analysis

The participant was the unit. We report means over participants with 95% t intervals, exact sign-flip permutation tests, and every participant's result. With eight people this test cannot give a P value below 0.008. Only one contrast was primary, and other P values are not corrected for multiple comparisons.

Code was developed on three participants (two from the daily-activity data, one from the exercise data). From them we knew before writing the protocol that poor windows were concentrated in active periods; we had not calculated any session-mean or selection error. The protocol fixed the index, method and level before the full analysis. It is an internal document and was not publicly registered. Its timing rests on our own file record, because it entered version control only after the first results existed. Post hoc analyses are identified as such. Separately written code recalculated the main results from the extracted signals.

## Results

### Accuracy per window and accuracy of the session mean

In the daily-activity data, keeping the best half of the windows reduced the mean absolute error per window from {{results:dalia/primary/mae_all/mean|f1}} to {{results:dalia/primary/mae/mean|f1}} bpm and helped all 15 people. By the usual report, filtering worked.

The session mean told a different story (Table 1). Absolute total error was {{results:dalia/primary/absT|f1}} bpm after filtering and {{results:dalia/primary/absT_random|f1}} bpm after random deletion, a difference of {{results:dalia/primary/primary/mean|s1}} bpm (95% CI {{results:dalia/primary/primary/ci|s1}}; P = {{results:dalia/primary/primary/p|f2}}). Filtering did better in {{results:dalia/primary/primary/neg|i}} people and worse in {{results:dalia/primary/primary/pos|i}} (Figure 2). The interval includes a useful improvement and a small harm.

Two effects had nearly cancelled. The PPG method read too low overall, and filtering shrank that measurement error from {{results:dalia/primary/T_all/mean|s1}} to {{results:dalia/primary/M/mean|s1}} bpm. At the same time it introduced a selection error of {{results:dalia/primary/S/mean|s1}} bpm (95% CI {{results:dalia/primary/S/ci|s1}}; P < 0.001). Selection error was negative in all 15 people, from {{results:dalia/primary/S/min|s1}} to {{results:dalia/primary/S/max|s1}} bpm, and exceeded 3 bpm in {{results:dalia/primary/n_absS_over_3|i}}. Shifting the same pattern of gaps elsewhere in the session gave an average absolute selection error of {{results:dalia/primary/absS_shift|f1}} bpm, so clustering of gaps does not explain it.

**Table 1. Effect of keeping the best 50% of windows on the session mean heart rate (bpm).** Values are means over participants (95% CI).

| | Daily activity (n = 15) | Exercise (n = 8) |
|---|---|---|
| Mean absolute error per window, all windows | {{results:dalia/primary/mae_all/mean|f1}} | {{results:wrist/primary/mae_all/mean|f1}} |
| Mean absolute error per window, retained windows | {{results:dalia/primary/mae/mean|f1}} | {{results:wrist/primary/mae/mean|f1}} |
| Selection error | {{results:dalia/primary/S/mean|s1}} ({{results:dalia/primary/S/ci|s1}}) | {{results:wrist/primary/S/mean|s1}} ({{results:wrist/primary/S/ci|s1}}) |
| Measurement error | {{results:dalia/primary/M/mean|s1}} ({{results:dalia/primary/M/ci|s1}}) | {{results:wrist/primary/M/mean|s1}} ({{results:wrist/primary/M/ci|s1}}) |
| Total error | {{results:dalia/primary/T/mean|s1}} ({{results:dalia/primary/T/ci|s1}}) | {{results:wrist/primary/T/mean|s1}} ({{results:wrist/primary/T/ci|s1}}) |
| Absolute total error, filtering | {{results:dalia/primary/absT|f1}} | {{results:wrist/primary/absT|f1}} |
| Absolute total error, random deletion | {{results:dalia/primary/absT_random|f1}} | {{results:wrist/primary/absT_random|f1}} |
| **Primary outcome: difference** | {{results:dalia/primary/primary/mean|s1}} ({{results:dalia/primary/primary/ci|s1}}) | {{results:wrist/primary/primary/mean|s1}} ({{results:wrist/primary/primary/ci|s1}}) |

### Strength of filtering

The two errors moved in opposite directions as more windows were discarded (Figure 1). With the primary method, total error was lowest with about 70% of windows retained ({{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/absT|f1}} bpm) and at 20% was higher than with no filtering ({{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/absT|f1}} versus {{results:dalia/primary/absT_all|f1}} bpm). Error per window, the figure usually reported, fell throughout, to {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/mae|f1}} bpm.

![**Figure 1. Error by share of windows retained, daily-activity data.** Quality index: template correlation. (a) Primary heart-rate method. (b) Beat detection. Selection error is the same in both because it comes from the ECG alone.](../07_Figures/figure1.png)

![**Figure 2. Every participant, with half of the windows retained.** (a) Selection error. (b) Primary outcome. Participants are in the same order in both panels.](../07_Figures/figure2.png)

### Other heart-rate methods and quality indices

With half the windows retained, filtering helped the session mean, relative to random deletion, for the uncorrected spectral peak ({{results:dalia/estimator/spec/primary/mean|s1}} bpm, 95% CI {{results:dalia/estimator/spec/primary/ci|s1}}), and harmed it for beat detection ({{results:dalia/estimator/beat/primary/mean|s1}}, {{results:dalia/estimator/beat/primary/ci|s1}}). For path tracking the interval included zero ({{results:dalia/estimator/track/primary/mean|s1}}, {{results:dalia/estimator/track/primary/ci|s1}}). Path tracking and beat detection had the smaller errors to begin with, and so had less to gain. With beat detection, error per window nearly halved ({{results:dalia/estimator/beat/mae_all/mean|f1}} to {{results:dalia/estimator/beat/mae/mean|f1}} bpm) and improved in all 15 people, yet the session mean became less accurate than with no filtering in {{posthoc:dalia/beat/mean_worse|i}} of them (post hoc count).

Selection error was negative in every person with every practical index: {{results:dalia/index/skew/S/mean|s1}} bpm with skewness, {{results:dalia/index/purity/S/mean|s1}} with spectral purity and {{results:dalia/index/accel/S/mean|s1}} with low acceleration. For these three, filtering with the primary heart-rate method was worse than random deletion ({{results:dalia/index/skew/primary/mean|s1}}, {{results:dalia/index/purity/primary/mean|s1}} and {{results:dalia/index/accel/primary/mean|s1}} bpm; all intervals above zero). Even the oracle, which removed the worst errors exactly, had a selection error of {{results:dalia/index/oracle/S/mean|s1}} bpm (95% CI {{results:dalia/index/oracle/S/ci|s1}}), although its session means were much more accurate than those after random deletion.

The published cut-off of the primary index retained {{results:dalia/one_threshold/published/coverage/mean|p0}}% of windows on average, but from {{results:dalia/one_threshold/published/coverage/min|p0}}% to {{results:dalia/one_threshold/published/coverage/max|p0}}% depending on the person. Error per window was {{results:dalia/one_threshold/published/mae|f1}} bpm and selection error {{results:dalia/one_threshold/published/S/mean|s1}} bpm ({{results:dalia/one_threshold/published/S/ci|s1}}).

### What was discarded

Retention followed activity (Figure 3a). Half of all windows were kept, but {{results:dalia/activity/template/sitting/kept/mean|p0}}% of those from sitting and {{results:dalia/activity/template/working/kept/mean|p0}}% from desk work, against {{results:dalia/activity/template/walking/kept/mean|p0}}% from walking, {{results:dalia/activity/template/stairs/kept/mean|p0}}% from stairs and {{results:dalia/activity/template/table_soccer/kept/mean|p0}}% from table soccer. One person kept no windows from the stairs. The changed mix of activities accounted for {{results:dalia/primary/between/mean|s1}} bpm of the selection error and changes within activities for {{results:dalia/primary/within/mean|s1}} bpm.

True heart rate averaged {{posthoc:dalia/sub/discarded_minus_retained_ecg/mean|f1}} bpm higher in discarded than in retained windows (post hoc; 95% CI {{posthoc:dalia/sub/discarded_minus_retained_ecg/ci|f1}}). Among windows with similar movement, within tenths of each person's acceleration, the difference was {{posthoc:dalia/discarded_minus_retained_same_movement/mean|f1}} bpm ({{posthoc:dalia/discarded_minus_retained_same_movement/ci|f1}}). Movement therefore appears to explain most of the selection.

The share of time at or above 100 bpm, from the ECG, fell from {{results:dalia/primary/hi_all|p0}}% of all windows to {{results:dalia/primary/hi_kept|p0}}% of retained ones, and fell in all 15 people. The highest retained heart rate was {{results:dalia/primary/peak/mean|s1}} bpm from the true peak on average, against {{results:dalia/primary/peak_random|s1}} after random deletion. This difference was uncertain ({{results:dalia/primary/peak_vs_random/mean|s1}} bpm, 95% CI {{results:dalia/primary/peak_vs_random/ci|s1}}) and came mostly from one person who lost 22 bpm.

### Remedies

Weighting retained windows back to the session's mix of activities reduced average absolute selection error from {{results:dalia/primary/absS|f1}} to {{results:dalia/primary/remedy_activity/absS|f1}} bpm. Weighting by acceleration reduced it to {{results:dalia/primary/remedy_accel/absS|f1}} bpm, with a signed mean of {{results:dalia/primary/remedy_accel/S/mean|s1}} bpm (95% CI {{results:dalia/primary/remedy_accel/S/ci|s1}}; Figure 3b). Absolute total error fell from {{results:dalia/primary/absT|f1}} to {{results:dalia/primary/remedy_activity/absT|f1}} and {{results:dalia/primary/remedy_accel/absT|f1}} bpm. Compared with no filtering, filtering plus acceleration weighting brought the session mean closer to the truth on average for all four heart-rate methods: absolute error changed by {{posthoc:dalia/beat/weighted_accel_vs_unfiltered/mean|s1}} bpm for beat detection and up to {{posthoc:dalia/spec/weighted_accel_vs_unfiltered/mean|s1}} bpm for the plain spectral peak (post hoc).

The remedy has limits. When filtering used acceleration itself, whole bands of movement had no retained windows, and {{results:dalia/index/accel/remedy_accel/absS|f1}} bpm of selection error remained after weighting. Weights cannot restore what was never kept.

![**Figure 3. Which windows are kept, and two remedies, daily-activity data.** (a) Share of windows retained by activity (mean over participants, 95% CI) against mean ECG heart rate during it. (b) Selection error in each person before and after weighting; black bars are means.](../07_Figures/figure3.png)

### Exercise data

Here the PPG methods largely failed: error per window averaged {{results:wrist/primary/mae_all/mean|f1}} bpm with the primary method and {{results:wrist/estimator/beat/mae_all/mean|f1}} bpm with beat detection. Inspection of the spectra showed PPG following arm movement in most records. Template correlation did not identify good windows, and error per window was no lower after filtering ({{results:wrist/primary/mae/mean|f1}} bpm). Rhythmic arm movement can produce regular, pulse-like waves: walking windows, whose error was largest, were retained most often ({{results:wrist/activity/template/walk/kept/mean|p0}}%). The primary contrast was {{results:wrist/primary/primary/mean|s1}} bpm (95% CI {{results:wrist/primary/primary/ci|s1}}) and selection error {{results:wrist/primary/S/mean|s1}} bpm ({{results:wrist/primary/S/ci|s1}}), negative in four people and positive in four. These data neither support nor contradict the main finding.

### Sensitivity analyses

Selection error in the daily-activity data ranged only from {{results:dalia/sensitivity/without_transition/S/mean|s1}} to {{results:dalia/sensitivity/reference_shift_plus_2s/S/mean|s1}} bpm, and the primary contrast from {{results:dalia/sensitivity/without_development/primary/mean|s1}} to {{results:dalia/sensitivity/without_transition/primary/mean|s1}} bpm, with overlapping windows, other window positions, a 2-second shift of the reference, and omission of transition periods or of the two development participants. PPG and ECG were best aligned within one 2-second step in every daily-activity recording. With any one person omitted, mean selection error ranged from {{posthoc:dalia/sub/S_leave_one_out|s1}} bpm.

## Discussion

In 15 people going about ordinary activities, discarding the poorer half of the PPG halved the error of each remaining reading and made the remaining data describe a calmer person. Average heart rate in the retained windows was about 6 bpm below the true session average, before any error in reading the PPG. The gain in measurement and the loss in representation were of similar size, so the session average was not clearly better than after deleting windows at random. We did not show that filtering harms session averages in general. The result depended on the heart-rate method: the better methods gained less from filtering but suffered the same selection.

The mechanism is simple. Movement spoils the PPG and also raises heart rate. Once movement was held constant, discarded and retained windows had similar heart rates. That is why weighting by acceleration worked: these data are missing in a way that a second, always available sensor largely explains, which is the situation in which weighting is expected to help [@ipw]. It may work less well where heart rate rises without movement, such as in fever, anxiety or arrhythmia, or where quality depends on perfusion or rhythm.

These findings bear on how wearables are validated. A statement such as "error of 4 bpm after removing poor-quality data" describes a selected part of the day. Studies that compare devices or algorithms at different levels of retention are comparing different samples of behaviour. We suggest that reports of filtered data give, first, the share of windows retained overall and by activity or movement level; second, where an ECG is available, its mean over all windows and over retained windows, whose difference is the selection error; and third, for any session or daily average, a version weighted by movement. The first and third need no ECG. Existing guidance on wearable heart rate addresses devices, conditions and data processing [@interlive; @nelson] and is a natural home for such an item.

Clinical and research users should be careful with averages, time above a threshold and activity-related heart rates from filtered data. In our main dataset, time at or above 100 bpm was understated by about 30%. Resting heart rate, which relies on still periods, should be much less affected, though we did not test it.

### Limitations

The samples are small: 15 and 8 people, mostly young adults without reported disease, each recorded once. The direction of selection was the same in all 15, but its size in other populations is unknown. The interval for the primary outcome is wide enough to include a worthwhile benefit. The daily-activity protocol packed varied activity into 2.5 hours, whereas a full day includes sleep and long sedentary periods, so selection over 24 hours could be smaller or larger. In the exercise data the methods performed too poorly for a fair test.

Our heart-rate methods are deliberately simple. The primary one had an error of {{results:dalia/primary/mae_all/mean|f1}} bpm. On the same data the dataset's authors reported 15.6 and 11.1 bpm for two non-learning methods and 7.7 bpm for a neural network [@reiss]; commercial devices use proprietary methods and their own, usually undisclosed, filtering. A better method would reduce measurement error but, for a given index and retention, leave selection error unchanged. The published index was developed for another sensor and we used it mainly for ranking, with half of the windows retained in everyone. In use, thresholds are fixed and coverage differs between people. Signal quality itself has no agreed definition [@wu]. The remedies were specified in advance but could be tested properly in only one dataset, and need confirmation elsewhere.

## Conclusion

Quality filtering improves the heart rates that remain and changes what they represent. In this sample it systematically removed active periods with high heart rates. Accuracy after filtering should be reported together with what was removed, and averages from filtered data should be weighted by movement or presented as averages of quiet, readable periods.

## Data availability

PPG-DaLiA is available from the UCI Machine Learning Repository (https://doi.org/10.24432/C53890, CC BY 4.0). Wrist PPG During Exercise 1.0.0 is available from PhysioNet (https://doi.org/10.13026/C2PQ1X, Open Data Commons Attribution License 1.0).

## Code availability

The protocol, code and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study reanalysed public, de-identified data. Consent and approval for the original studies are described by their authors. [AUTHOR TO CONFIRM institutional requirements]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. The check of the main results used separately written code by the same AI system. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

{{REFERENCES}}
