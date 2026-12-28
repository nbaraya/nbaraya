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

**Results.** During daily activities, filtering cut the mean error per window from 15.7 to 7.9 beats per minute (bpm). It did not clearly improve the session mean: absolute error changed by −0.8 bpm relative to random deletion (95% CI −2.8 to +1.2). Selection error was −5.8 bpm (−7.4 to −4.3) and negative in all 15 people, offsetting most of the gain in measurement. Sitting windows were kept 86% of the time and stair-climbing windows 23%. Weighting retained windows by the session's acceleration levels reduced average absolute selection error from 5.8 to 1.0 bpm. In the exercise data, heart-rate estimation largely failed and results were inconclusive.

**Conclusions.** In this small sample, quality filtering removed active, high-heart-rate periods. Accuracy in retained data should be reported with coverage by activity or movement, and session averages should be reweighted or qualified.

## Introduction

Wrist-worn devices measure heart rate with light. The photoplethysmogram (PPG) follows the pulse well at rest and poorly when the arm moves; in one comparison of wearables, error was on average 30% higher during activity than at rest [1]. The usual response is to score the quality of each short segment and discard the poor ones. Many quality indices exist, based on the shape of the pulse, its regularity or the distribution of the signal [2,3,4,5], and discarding low-scoring segments does make the remaining heart rates more accurate [6,7].

That accuracy describes the segments that were kept. Someone using the device often wants to know something else: the person's average heart rate over the day, the peak, or how long it was raised. If the discarded segments come mostly from walking, climbing stairs and cycling, the average of what remains is too low even if every retained reading is perfect. In statistical terms the data are not missing at random [8], and no improvement in accuracy per reading can reveal it.

Gaps in wearable heart-rate data have been described [9], and their effects on heart-rate variability have been studied by deleting or simulating missing beats [10,11,12]. A recent letter compared quality checks by accuracy and by the share of the recording kept [7], using one of the datasets we use here. We found no study that measured how far quality filtering itself shifts a person's average heart rate. Doing so requires a complete reference: an ECG that continues to record while the PPG is unusable.

Two open datasets provide this. We separated the error in a person's session average into a part due to which windows were kept and a part due to misreading the windows that were kept, and compared filtering with deleting the same number of windows at random.

## Methods

### Data

*Daily activity.* PPG-DaLiA contains wrist PPG and acceleration (Empatica E4) and chest ECG from 15 people (seven men, eight women, mean age 31 years) who sat, climbed stairs, played table soccer, cycled, drove, had lunch, walked and worked at a desk, with periods of transition between them [13]. Recordings lasted about 2.5 hours, or 1.5 hours for one person after a hardware fault. The dataset's authors aligned the devices and supply ECG heart rates from manually checked beats.

*Exercise.* Wrist PPG During Exercise contains recordings from eight people who walked, ran or cycled indoors, usually for 4 to 10 minutes each, with chest ECG and hand-identified beats [14,15]. We joined each person's one to three records and treated them as one session. The two datasets were analysed separately and never pooled.

### Windows and heart rate

We divided each recording into 8-second windows. The convention is to start a new window every 2 seconds, so that neighbours share data. Our main analysis used non-overlapping windows (16,181 in the daily-activity data and 836 in the exercise data) and overlapping windows were a sensitivity analysis. The reference was the mean instantaneous ECG heart rate in the same window.

The primary PPG estimate was the highest peak, between 40 and 190 bpm, in the PPG frequency spectrum after subtracting the acceleration spectrum. Both were scaled to their maximum, and the acceleration was weighted by the amount of movement. This follows the principle of earlier methods [16] in a form simple enough to check, and it treats each window independently. Three alternatives were the spectral peak without motion correction, a path-tracking method that favours gradual changes in heart rate across the recording, and detection of individual beats [17].

### Quality filtering

The primary quality index was template correlation: the average correlation of each pulse in a window with the window's mean pulse, combined with rules that reject implausible rhythms [2]. It was designed to decide whether a reliable heart rate can be obtained. Alternatives were the skewness of the signal [3], spectral purity (the share of power near the main peak) and low acceleration. We could not use the perfusion index because the Empatica signal has no steady component. As a benchmark, an "oracle" index discarded the windows with the largest true error, which only a perfect detector of errors could do.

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

In the daily-activity data, keeping the best half of the windows reduced the mean absolute error per window from 15.7 to 7.9 bpm and helped all 15 people. By the usual report, filtering worked.

The session mean told a different story (Table 1). Absolute total error was 10.3 bpm after filtering and 11.1 bpm after random deletion, a difference of −0.8 bpm (95% CI −2.8 to +1.2; P = 0.42). Filtering did better in 7 people and worse in 8 (Figure 2). The interval includes a useful improvement and a small harm.

Two effects had nearly cancelled. The PPG method read too low overall, and filtering shrank that measurement error from −11.1 to −4.4 bpm. At the same time it introduced a selection error of −5.8 bpm (95% CI −7.4 to −4.3; P < 0.001). Selection error was negative in all 15 people, from −12.5 to −2.0 bpm, and exceeded 3 bpm in 13. Shifting the same pattern of gaps elsewhere in the session gave an average absolute selection error of 1.7 bpm, so clustering of gaps does not explain it.

**Table 1. Effect of keeping the best 50% of windows on the session mean heart rate (bpm).** Values are means over participants (95% CI).

| | Daily activity (n = 15) | Exercise (n = 8) |
|---|---|---|
| Mean absolute error per window, all windows | 15.7 | 46.2 |
| Mean absolute error per window, retained windows | 7.9 | 51.7 |
| Selection error | −5.8 (−7.4 to −4.3) | −2.3 (−6.1 to +1.5) |
| Measurement error | −4.4 (−7.1 to −1.8) | +17.3 (−21.1 to +55.7) |
| Total error | −10.3 (−13.2 to −7.4) | +15.0 (−22.0 to +51.9) |
| Absolute total error, filtering | 10.3 | 37.3 |
| Absolute total error, random deletion | 11.1 | 33.7 |
| **Primary outcome: difference** | −0.8 (−2.8 to +1.2) | +3.5 (−3.2 to +10.3) |

### Strength of filtering

The two errors moved in opposite directions as more windows were discarded (Figure 1). With the primary method, total error was lowest with about 70% of windows retained (9.3 bpm) and at 20% was higher than with no filtering (15.2 versus 11.1 bpm). Error per window, the figure usually reported, fell throughout, to 2.9 bpm.

![**Figure 1. Error by share of windows retained, daily-activity data.** Quality index: template correlation. (a) Primary heart-rate method. (b) Beat detection. Selection error is the same in both because it comes from the ECG alone.](../07_Figures/figure1.png)

![**Figure 2. Every participant, with half of the windows retained.** (a) Selection error. (b) Primary outcome. Participants are in the same order in both panels.](../07_Figures/figure2.png)

### Other heart-rate methods and quality indices

With half the windows retained, filtering helped the session mean, relative to random deletion, for the uncorrected spectral peak (−2.8 bpm, 95% CI −5.1 to −0.5), and harmed it for beat detection (+2.4, +0.4 to +4.4). For path tracking the interval included zero (+1.6, −0.4 to +3.6). Path tracking and beat detection had the smaller errors to begin with, and so had less to gain. With beat detection, error per window nearly halved (9.1 to 4.8 bpm) and improved in all 15 people, yet the session mean became less accurate than with no filtering in 12 of them (post hoc count).

Selection error was negative in every person with every practical index: −5.6 bpm with skewness, −5.3 with spectral purity and −9.6 with low acceleration. For these three, filtering with the primary heart-rate method was worse than random deletion (+3.6, +2.8 and +3.5 bpm; all intervals above zero). Even the oracle, which removed the worst errors exactly, had a selection error of −3.5 bpm (95% CI −4.8 to −2.1), although its session means were much more accurate than those after random deletion.

The published cut-off of the primary index retained 35% of windows on average, but from 9% to 63% depending on the person. Error per window was 3.9 bpm and selection error −9.6 bpm (−11.6 to −7.6).

### What was discarded

Retention followed activity (Figure 3a). Half of all windows were kept, but 86% of those from sitting and 71% from desk work, against 23% from walking, 23% from stairs and 23% from table soccer. One person kept no windows from the stairs. The changed mix of activities accounted for −4.4 bpm of the selection error and changes within activities for −1.5 bpm.

True heart rate averaged 11.7 bpm higher in discarded than in retained windows (post hoc; 95% CI 8.6 to 14.8). Among windows with similar movement, within tenths of each person's acceleration, the difference was 0.7 bpm (−1.0 to 2.3). Movement therefore appears to explain most of the selection.

The share of time at or above 100 bpm, from the ECG, fell from 27% of all windows to 19% of retained ones, and fell in all 15 people. The highest retained heart rate was −3.1 bpm from the true peak on average, against −1.0 after random deletion. This difference was uncertain (−2.1 bpm, 95% CI −5.2 to +1.0) and came mostly from one person who lost 22 bpm.

### Remedies

Weighting retained windows back to the session's mix of activities reduced average absolute selection error from 5.8 to 1.9 bpm. Weighting by acceleration reduced it to 1.0 bpm, with a signed mean of −0.4 bpm (95% CI −1.2 to +0.4; Figure 3b). Absolute total error fell from 10.3 to 8.0 and 6.8 bpm. Compared with no filtering, filtering plus acceleration weighting brought the session mean closer to the truth on average for all four heart-rate methods: absolute error changed by −1.5 bpm for beat detection and up to −6.1 bpm for the plain spectral peak (post hoc).

The remedy has limits. When filtering used acceleration itself, whole bands of movement had no retained windows, and 8.3 bpm of selection error remained after weighting. Weights cannot restore what was never kept.

![**Figure 3. Which windows are kept, and two remedies, daily-activity data.** (a) Share of windows retained by activity (mean over participants, 95% CI) against mean ECG heart rate during it. (b) Selection error in each person before and after weighting; black bars are means.](../07_Figures/figure3.png)

### Exercise data

Here the PPG methods largely failed: error per window averaged 46.2 bpm with the primary method and 31.0 bpm with beat detection. Inspection of the spectra showed PPG following arm movement in most records. Template correlation did not identify good windows, and error per window was no lower after filtering (51.7 bpm). Rhythmic arm movement can produce regular, pulse-like waves: walking windows, whose error was largest, were retained most often (69%). The primary contrast was +3.5 bpm (95% CI −3.2 to +10.3) and selection error −2.3 bpm (−6.1 to +1.5), negative in four people and positive in four. These data neither support nor contradict the main finding.

### Sensitivity analyses

Selection error in the daily-activity data ranged only from −6.8 to −5.8 bpm, and the primary contrast from −1.1 to +0.0 bpm, with overlapping windows, other window positions, a 2-second shift of the reference, and omission of transition periods or of the two development participants. PPG and ECG were best aligned within one 2-second step in every daily-activity recording. With any one person omitted, mean selection error ranged from −6.1 to −5.4 bpm.

## Discussion

In 15 people going about ordinary activities, discarding the poorer half of the PPG halved the error of each remaining reading and made the remaining data describe a calmer person. Average heart rate in the retained windows was about 6 bpm below the true session average, before any error in reading the PPG. The gain in measurement and the loss in representation were of similar size, so the session average was not clearly better than after deleting windows at random. We did not show that filtering harms session averages in general. The result depended on the heart-rate method: the better methods gained less from filtering but suffered the same selection.

The mechanism is simple. Movement spoils the PPG and also raises heart rate. Once movement was held constant, discarded and retained windows had similar heart rates. That is why weighting by acceleration worked: these data are missing in a way that a second, always available sensor largely explains, which is the situation in which weighting is expected to help [18]. It may work less well where heart rate rises without movement, such as in fever, anxiety or arrhythmia, or where quality depends on perfusion or rhythm.

These findings bear on how wearables are validated. A statement such as "error of 4 bpm after removing poor-quality data" describes a selected part of the day. Studies that compare devices or algorithms at different levels of retention are comparing different samples of behaviour. We suggest that reports of filtered data give, first, the share of windows retained overall and by activity or movement level; second, where an ECG is available, its mean over all windows and over retained windows, whose difference is the selection error; and third, for any session or daily average, a version weighted by movement. The first and third need no ECG. Existing guidance on wearable heart rate addresses devices, conditions and data processing [19,20] and is a natural home for such an item.

Clinical and research users should be careful with averages, time above a threshold and activity-related heart rates from filtered data. In our main dataset, time at or above 100 bpm was understated by about 30%. Resting heart rate, which relies on still periods, should be much less affected, though we did not test it.

### Limitations

The samples are small: 15 and 8 people, mostly young adults without reported disease, each recorded once. The direction of selection was the same in all 15, but its size in other populations is unknown. The interval for the primary outcome is wide enough to include a worthwhile benefit. The daily-activity protocol packed varied activity into 2.5 hours, whereas a full day includes sleep and long sedentary periods, so selection over 24 hours could be smaller or larger. In the exercise data the methods performed too poorly for a fair test.

Our heart-rate methods are deliberately simple. The primary one had an error of 15.7 bpm. On the same data the dataset's authors reported 15.6 and 11.1 bpm for two non-learning methods and 7.7 bpm for a neural network [13]; commercial devices use proprietary methods and their own, usually undisclosed, filtering. A better method would reduce measurement error but, for a given index and retention, leave selection error unchanged. The published index was developed for another sensor and we used it mainly for ranking, with half of the windows retained in everyone. In use, thresholds are fixed and coverage differs between people. Signal quality itself has no agreed definition [21]. The remedies were specified in advance but could be tested properly in only one dataset, and need confirmation elsewhere.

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

1. Bent B, Goldstein BA, Kibbe WA, Dunn JP. Investigating sources of inaccuracy in wearable optical heart rate sensors. npj Digital Medicine. 2020;3:18. https://doi.org/10.1038/s41746-020-0226-6

2. Orphanidou C, Bonnici T, Charlton P, Clifton D, Vallance D, Tarassenko L. Signal-quality indices for the electrocardiogram and photoplethysmogram: derivation and applications to wireless monitoring. IEEE Journal of Biomedical and Health Informatics. 2015;19:832-838. https://doi.org/10.1109/jbhi.2014.2338351

3. Elgendi M. Optimal Signal Quality Index for Photoplethysmogram Signals. Bioengineering. 2016;3:21. https://doi.org/10.3390/bioengineering3040021

4. Li Q, Clifford GD. Dynamic time warping and machine learning for signal quality assessment of pulsatile signals. Physiological Measurement. 2012;33:1491-1501. https://doi.org/10.1088/0967-3334/33/9/1491

5. Moscato S, Lo Giudice S, Massaro G, Chiari L. Wrist Photoplethysmography Signal Quality Assessment for Reliable Heart Rate Estimate and Morphological Analysis. Sensors. 2022;22:5831. https://doi.org/10.3390/s22155831

6. Zhao Y, Lahdenoja O, Sandelin J, Seifizarei S, Anzanpour A, Lehto J, et al. Assessing the impact of signal quality on heart rate detection from long-term clinical wrist PPG under varying cardiac rhythms. Biomedical Signal Processing and Control. 2026;112:108688. https://doi.org/10.1016/j.bspc.2025.108688

7. Singh S, Kaur A. Accuracy-Based Signal Quality Assessment for Wrist-Worn PPG Heart-Rate Sensors in Daily Life. IEEE Sensors Letters. 2027;11:7000304-7000304. https://doi.org/10.1109/lsens.2026.3760465

8. Rubin DB. Inference and missing data. Biometrika. 1976;63:581-592. https://doi.org/10.1093/biomet/63.3.581

9. Collins T, Woolley SI, Oniani S, Pandyan A. Quantifying Missingness in Wearable Heart Rate Recordings. Studies in Health Technology and Informatics. 2021;281:1077-1078. https://doi.org/10.3233/shti210352

10. Cajal D, Hernando D, Lázaro J, Laguna P, Gil E, Bailón R. Effects of Missing Data on Heart Rate Variability Metrics. Sensors. 2022;22:5774. https://doi.org/10.3390/s22155774

11. Davis-Wilson H, Hegarty-Craver M, Gaur P, Boyce M, Holt JR, Preble E, et al. Effects of Missing Data on Heart Rate Variability Measured From A Smartwatch: Exploratory Observational Study. JMIR Formative Research. 2025;9:e53645. https://doi.org/10.2196/53645

12. Vila G, Godin C, Charbonnier S, Campagne A. Real-Time Quality Index to Control Data Loss in Real-Life Cardiac Monitoring Applications. Sensors. 2021;21:5357. https://doi.org/10.3390/s21165357

13. Reiss A, Indlekofer I, Schmidt P, Van Laerhoven K. Deep PPG: Large-Scale Heart Rate Estimation with Convolutional Neural Networks. Sensors. 2019;19:3079. https://doi.org/10.3390/s19143079

14. Jarchi D, Casson A. Description of a Database Containing Wrist PPG Signals Recorded during Physical Exercise with Both Accelerometer and Gyroscope Measures of Motion. Data. 2016;2:1. https://doi.org/10.3390/data2010001

15. Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PC, Mark RG, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101. https://doi.org/10.1161/01.cir.101.23.e215

16. Salehizadeh S, Dao D, Bolkhovsky J, Cho C, Mendelson Y, Chon K. A Novel Time-Varying Spectral Filtering Algorithm for Reconstruction of Motion Artifact Corrupted Heart Rate Signals During Intense Physical Activities Using a Wearable Photoplethysmogram Sensor. Sensors. 2015;16:10. https://doi.org/10.3390/s16010010

17. Elgendi M, Norton I, Brearley M, Abbott D, Schuurmans D. Systolic Peak Detection in Acceleration Photoplethysmograms Measured from Emergency Responders in Tropical Conditions. PLoS ONE. 2013;8:e76585. https://doi.org/10.1371/journal.pone.0076585

18. Seaman SR, White IR. Review of inverse probability weighting for dealing with missing data. Statistical Methods in Medical Research. 2011;22:278-295. https://doi.org/10.1177/0962280210395740

19. Mühlen JM, Stang J, Lykke Skovgaard E, Judice PB, Molina-Garcia P, Johnston W, et al. Recommendations for determining the validity of consumer wearable heart rate devices: expert statement and checklist of the INTERLIVE Network. British Journal of Sports Medicine. 2021;55:767-779. https://doi.org/10.1136/bjsports-2020-103148

20. Nelson BW, Low CA, Jacobson N, Areán P, Torous J, Allen NB. Guidelines for wrist-worn consumer wearable assessment of heart rate in biobehavioral research. npj Digital Medicine. 2020;3:90. https://doi.org/10.1038/s41746-020-0297-4

21. Su YW, Hao CC, Liu GR, Sheu YC, Wu HT. Reconsider photoplethysmogram signal quality assessment in the free living environment. medRxiv. 2024. https://doi.org/10.1101/2024.02.26.24303386
