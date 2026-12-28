---
title: "Same electrocardiogram, different decision: replacing the measurement software beneath a frozen prediction model"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Stable accuracy, unstable decisions: portability of ECG prediction models across measurement software. (2) What changes when an ECG prediction model meets a different vendor's measurements?

**Keywords:** electrocardiography; clinical prediction model; measurement heterogeneity; external validity; reclassification; machine learning

## Abstract

**Background.** Prediction models often use electrocardiogram (ECG) measurements computed by proprietary software that differs between hospitals. We asked how often a frozen model changes its decision when only that software changes.

**Methods.** We used 21,795 ECGs from 18,868 patients in PTB-XL, each measured by two commercial programs (GE Marquette 12SL and Glasgow Uni-G) and one open-source program (ECGDeli). Gradient-boosted models for five diagnostic categories were trained on one program's measurements and applied, unchanged, to the same held-out ECGs measured by the other. The primary outcome was the proportion of ECGs whose decision changed at a threshold set for 90% specificity, minus the proportion that changed when the model was refitted on resampled data.

**Results.** In 2,198 test ECGs, exchanging the two commercial programs lowered mean area under the ROC curve only from 0.927 to 0.923. It changed 5.5% of decisions per diagnosis, against 3.2% with refitting, an excess of 2.3 percentage points (95% CI 2.0 to 2.7); the excess was 2.0 points (1.7 to 2.3) after feature definitions were aligned more strictly. At least one of five decisions changed in 21.9–24.2% of ECGs (14–15% with refitting). After the change, 43% of altered decisions were correct, so gains largely offset losses. New thresholds, score recalibration and feature mapping left 5.2–5.7% of decisions changed. Substituting ECGDeli, whose features share names but not definitions, changed 50% of decisions.

**Conclusions.** Discrimination and calibration can look preserved after a change of measurement software while individual decisions change. Validation across software should also report decision agreement in the same patients.

## Introduction

An ECG machine does more than draw a tracing. It reports numbers: heart rate, PR interval, QRS duration, QT interval, and the heights of waves in each lead. Clinicians read those numbers, and prediction models are built on them. The numbers are not observed directly. They are estimates made by software that must decide where each wave starts and ends, and manufacturers make those decisions differently.

These differences are well documented. Comparisons of automated programs on the same tracings have found small average differences that grow when the ECG is abnormal, with mean QT differences of up to about 18 ms in patients with congenital long QT syndrome [1,2,3], and evaluations of ECG programs against reference databases date from the 1980s [4]. Such studies ask whether the measurements agree. A hospital deploying a prediction model needs to know something else: if our software is not the software the model was built on, will the model make the same decisions about our patients?

General theory gives reason for concern. Luijken and colleagues showed by simulation and in clinical examples that measuring a predictor differently at development and validation can impair calibration and discrimination [5,6]. That work describes performance across a population. Two versions of a model can, however, have the same accuracy while disagreeing about who is at risk, and a clinician meets the disagreement one patient at a time. Whether routine differences between ECG programs produce this pattern is unknown, partly because it is rarely possible to observe the same ECG through several programs.

PTB-XL+ makes it possible. It supplies measurements from three programs for each recording in PTB-XL, a large public ECG collection [7,8]. We used it to hold everything constant (patient, recording, diagnosis, model and threshold) except the measurement software. Because any refitted model also changes some decisions [9], we compared the effect of new software with the effect of simply refitting the model on resampled data.

## Methods

### Data

PTB-XL (version 1.0.3) contains 21,799 ten-second, 12-lead ECGs from 18,869 patients [7]. PTB-XL+ (version 1.0.1) adds features extracted by GE Marquette 12SL, the University of Glasgow program (Uni-G) [10] and the open-source ECGDeli toolbox [11], under a common naming scheme with consistent units [8]. We included every ECG with measurements from all three (21,795 ECGs, 18,868 patients; four ECGs lacked Uni-G features).

The outcomes were the five PTB-XL diagnostic superclasses: normal ECG, myocardial infarction, ST/T change, conduction disturbance and hypertrophy, derived from the cardiologist statements supplied with the dataset. One ECG can carry several. We used the dataset's own patient-disjoint folds: 1–8 for training (17,414 ECGs), 9 for setting thresholds and fitting corrections (2,183), and 10 for testing (2,198 ECGs, 1,904 patients).

### Predictors

For the main comparison of 12SL and Uni-G we used features supplied for both programs under the same name and unit: RR interval, PR interval, P duration, QRS duration and QT interval; P and T axes (as sine and cosine); and the amplitudes of the P, Q, R, S and T waves and of the ST segment in 12 leads. ECGDeli's global intervals are maxima across leads. They share names with the commercial measurements but not definitions, so we treated ECGDeli as a stress test of matching features by name. That analysis used the smaller set available from all three programs (without axes and ST amplitude).

### Models and decisions

The primary model was a gradient-boosted tree classifier (LightGBM) with fixed, untuned settings; an L2-penalised logistic regression was the secondary model. One model was fitted per diagnosis and source program. An ECG was "flagged" if its score exceeded the value giving 90% specificity in fold 9 with the source program. Model and threshold were then frozen and applied to the test ECGs twice: with the source program's measurements and with the other program's.

### Outcomes

The primary outcome was the *substitution change rate*, the proportion of test ECGs whose flagged status differed between the two, averaged over five diagnoses and both directions. As a negative control, we refitted each model on 20 patient-level bootstrap samples of the training data, reset its threshold, and counted changed decisions with the software unchanged (*refit change rate*). The primary contrast was the difference, with 2 percentage points set in advance as the smallest excess of interest.

Secondary outcomes were AUROC, average precision, Brier score, calibration intercept and slope, sensitivity and specificity; whether changed decisions became correct; subgroup results; and substitution of one feature group at a time. We tested five remedies: resetting the threshold, recalibrating the score, mapping each feature by quantiles, mapping each feature by paired linear regression (all fitted on fold 9), and training on both programs' measurements. We also counted disagreement between programs on conventional criteria (QRS ≥120 ms, PR >200 ms, Bazett-corrected QT ≥460 and ≥500 ms, Sokolow–Lyon voltage ≥3.5 mV) in all ECGs for which both programs reported the measurement.

### Statistical analysis

Confidence intervals came from 2,000 bootstrap resamples of test patients, holding models fixed. They describe uncertainty from the test sample and not from model development, which the refit control addresses. There was one primary contrast; everything else is descriptive. The analysis protocol was written and version-controlled before any model was fitted, but was not publicly registered. Analyses added after seeing the results are marked *post hoc*; they include one prompted by independent re-analysis, which showed that two amplitude features did not always describe the same part of a biphasic wave in both programs. Reporting follows TRIPOD+AI [12] where applicable. No model here is proposed for clinical use.

## Results

### Accuracy was preserved, but decisions changed

With the software unchanged, mean area under the receiver operating characteristic curve (AUROC) was 0.927. Exchanging the commercial programs reduced it to 0.923 (change −0.0039, 95% CI −0.0051 to −0.0027). The calibration slope moved from 1.00 to 0.98, specificity from 89.8% to 89.1%, and sensitivity from 78.9% to 77.8% (Table 1). By customary validation standards, the model transferred.

Yet 5.5% of decisions changed per diagnosis (95% CI 5.1 to 5.9), compared with 3.2% (3.0 to 3.3) after refitting. The excess was 2.3 percentage points (2.0 to 2.7), and the interval's lower end sits at the 2-point margin we had set as meaningful. Substitution changed more decisions than the average refit for every diagnosis in both directions (Figure 1), most of all for conduction disturbance (8.1% and 6.7%). Over all five diagnoses together, at least one decision changed in 24.2% of ECGs moving from 12SL to Uni-G and 21.9% in the other direction. Refitting alone changed 14.3% and 14.8% (*post hoc* comparator).

![**Figure 1. Exchanging commercial measurement software: accuracy and decisions.** (a) AUROC in test ECGs with the original software (grey) and after replacement (orange). (b) Percentage of test ECGs whose decision changed after replacement (orange; bars are 95% confidence intervals) and after refitting the model with software unchanged (grey; bars are the range of 20 refits). Circles, trained on 12SL; squares, trained on Uni-G.](../07_Figures/figure1.png)

### Why accuracy hides the changes

Changes went in both directions. On average 2.8% of ECGs became flagged and 2.6% became unflagged. After the change, 43% of altered decisions agreed with the reference diagnosis (range over models 26 to 61%), so new errors only slightly outnumbered corrections. Among ECGs correctly flagged with the original software, 5.6% lost their flag. Predicted risk shifted by at least 10 percentage points in 12.9% of predictions.

Most changes were in borderline cases (*post hoc*): predictions within 0.05 of the threshold made up 4.7% of all predictions and 34% of changes. Even so, 15% of changes came from predictions at least 0.20 away from it.

### Remedies

Standard corrections did little (Figure 2). Resetting the threshold or recalibrating the score left 5.2% of decisions changed; quantile mapping left 5.3%; paired linear mapping left 5.7% and reduced AUROC further. A model trained from the start on the target program's own measurements disagreed with the original model just as often (5.3%). Training on both programs' measurements performed best. It restored AUROC to 0.927 and lowered the change rate to 4.8%, an absolute reduction of 0.7 points (95% CI 0.4 to 1.0). Most of the disagreement remained.

![**Figure 2. Effect of five remedies.** (a) Percentage of decisions that still differ from the original. The dashed line is the change rate from refitting alone. (b) Mean AUROC; the dashed line is the value with the original software.](../07_Figures/figure2.png)

### Where disagreement comes from

No single feature group was responsible. Replacing only the global intervals changed 2.4% of decisions, ST amplitude 2.0%, QRS amplitudes 1.9%, T amplitude 1.8%, P amplitude 1.3% and axes 0.4%. Changes were more frequent in patients aged 65 or older (7.0% versus 4.1% in younger patients), but so were changes from refitting (3.8% versus 2.6%). Rates were similar in men (5.7%) and women (5.3%).

The programs' average measurements were close: Uni-G minus 12SL was 2.0 ms for QRS duration and 0.5 ms for QT. Scatter was wider, with 95% limits of agreement for QT of −34 to 35 ms. Conventional criteria were affected too (Table 2). Of ECGs that either program placed at a corrected QT of 500 ms or more, 72% were placed there by only one. Voltage criteria for hypertrophy were nearly unaffected (κ = 0.96). 

### How much is a matter of definition?

Some disagreement reflects convention and not measurement. 12SL reported no PR interval in 9.2% of ECGs, whereas Uni-G always reported one. When a P or T wave had two phases, the shared amplitude feature could refer to different phases in the two programs. We repeated the primary analysis after describing each P and T wave by its positive and negative phases in both programs, and removing P-wave intervals from both whenever either omitted them (*post hoc*). The change rate fell to 5.1%, against 3.1% with refitting. The excess was 2.0 points (95% CI 1.7 to 2.3), so most, but not all, of the effect persisted, and it can no longer be said to exceed our 2-point margin.

### Same name, different definition

When 12SL measurements were replaced by ECGDeli features with the same names and units, 50% of decisions changed and mean AUROC fell from 0.922 to 0.739 (Figure 3). Models trained and used with ECGDeli reached 0.914, so its features were informative but not interchangeable. The global QRS duration was on average 65 ms longer than 12SL's.

![**Figure 3. All three programs.** (a) Percentage of decisions changed and (b) mean AUROC, by software used at training (rows) and at deployment (columns). Features common to all three programs; gradient-boosted models.](../07_Figures/figure3.png)

### Robustness

Logistic regression was less accurate but showed the same pattern (change rate 6.2%, AUROC 0.880 to 0.875). At a threshold giving 90% sensitivity, substitution changed 7.4% of decisions and refitting 4.3% (excess 3.1 points, 2.8 to 3.5). When each of the ten folds served in turn as the test set, the excess was 2.3 points on average (range 1.9 to 2.4).

**Table 1. Performance of gradient-boosted models with the original software, after replacement, and after each remedy.** Means over five diagnoses and both directions of exchange, 2,198 test ECGs.

| | Decisions changed, % | AUROC | Average precision | Brier score | Calibration slope | Sensitivity, % | Specificity, % |
|---|---|---|---|---|---|---|---|
| Original software | – | 0.927 | 0.818 | 0.082 | 1.00 | 78.9 | 89.8 |
| Replaced, no action | 5.5 | 0.923 | 0.805 | 0.085 | 0.98 | 77.8 | 89.1 |
| New threshold | 5.2 | 0.923 | 0.805 | 0.085 | 0.98 | 77.5 | 89.6 |
| Recalibrated score | 5.2 | 0.923 | 0.805 | 0.084 | 0.99 | 77.5 | 89.6 |
| Quantile mapping | 5.3 | 0.922 | 0.803 | 0.085 | 0.97 | 77.9 | 89.5 |
| Paired linear mapping | 5.7 | 0.920 | 0.799 | 0.087 | 0.97 | 76.8 | 89.9 |
| Trained on both\* | 4.8 | 0.927 | 0.817 | 0.082 | 1.01 | 78.3 | 89.8 |

\*Changed decisions are counted against the same jointly trained model given the source program's measurements.

**Table 2. Conventional ECG criteria under two commercial programs, up to 21,795 ECGs.** ECGs are included where both programs reported the measurement.

| Criterion | ECGs | Met, 12SL, % | Met, Uni-G, % | Programs disagree, % (95% CI) | Only one program positive, % of those positive by either | κ |
|---|---|---|---|---|---|---|
| QRS ≥120 ms | 21,795 | 9.8 | 10.6 | 2.7 (2.5 to 2.9) | 23 | 0.85 |
| PR >200 ms | 19,785 | 9.6 | 7.9 | 4.3 (4.0 to 4.5) | 39 | 0.73 |
| QTc ≥460 ms | 21,706 | 17.6 | 15.8 | 8.4 (8.1 to 8.8) | 40 | 0.70 |
| QTc ≥500 ms | 21,706 | 3.2 | 1.6 | 2.7 (2.5 to 2.9) | 72 | 0.43 |
| Sokolow–Lyon ≥3.5 mV | 21,795 | 7.2 | 7.4 | 0.6 (0.5 to 0.6) | 7 | 0.96 |

## Discussion

Two commercial programs measured the same ECGs, and a frozen model reached similar accuracy with either. It did not reach the same decisions. About one decision in eighteen changed per diagnosis, roughly 1.7 times as many as when the model was refitted on resampled data. A validation study reporting only AUROC and calibration would have concluded that the software made no practical difference.

The explanation is simple. The programs differ little on average and scatter around one another in individual recordings. Average differences produce miscalibration, which validation detects and recalibration repairs. Scatter moves patients across the threshold in both directions, creating errors and corrections in similar numbers. That is also why remedies failed: thresholds, recalibration and feature mapping correct averages, and here there was little average error to correct. Joint training, which teaches a model how measurements vary, helped only modestly.

The finding is consistent with work on heterogeneous predictor measurement [5,6] but shifts attention from population performance to individual decisions, and it parallels evidence that refitted models can disagree about individuals while performing equally well [9]. It bears on concerns about clinical models that weaken or drift after deployment [13,14]: a software upgrade could alter patients' classifications while leaving monitored accuracy intact. Such upgrades are not minor events: in an earlier paired comparison, moving to a manufacturer's newer software changed mean QT by 12 to 24 ms, more than the difference between manufacturers [3].

How much this matters depends on use. The excess over refitting was 2.3 points, and 2.0 after feature definitions were aligned more strictly. Both are close to the smallest effect we had defined as meaningful, and most changes involved borderline predictions for which either decision is defensible. For population screening the effect may be tolerable. It is harder to dismiss where the software changes between a patient's visits, because a new flag might reflect the machine and not the heart. The disagreement about severe QT prolongation makes the same point without any machine learning, though Bazett correction exaggerates it at fast heart rates.

ECGDeli shows a separate and avoidable hazard. Its features passed a check of names and units and still wrecked performance, because the definitions differed. This is a property of our deliberately naive substitution, not a fault of ECGDeli. Subtler versions affected the commercial pair, in biphasic waves and unreported PR intervals. Data standards that harmonise names and units do not by themselves guarantee that a model input means the same thing.

We suggest three practices. Developers of models that use derived ECG measurements should name the program and version. Validation in a new software environment should include, where possible, a set of recordings processed by both programs, reporting the proportion of changed decisions beside a refit benchmark. Institutions changing ECG software should treat the change as a modification of every model downstream of it.

### Limitations

All ECGs come from one archive, recorded between 1989 and 1996, and we studied three programs at the versions fixed by PTB-XL+; newer releases may agree better or worse. Diagnostic labels are cardiologist statements, some made with automated reports in view, and are not clinical outcomes. The task, classifying diagnoses visible on the ECG, is a convenient test case and not a deployed product, so change rates for risk models in use may differ. Models that read the raw waveform avoid this problem, although not other site and device effects [15]. The refit control measures one kind of model instability; other benchmarks would give different excesses. Feature definitions were aligned from public documentation, and residual mismatches may remain. Our intervals condition on the fitted models. Finally, we cannot say which program was right in any given ECG.

## Conclusion

Replacing one commercial ECG measurement program with another left a prediction model's accuracy nearly intact while changing about 5% of its decisions per diagnosis, and the usual corrections did not prevent it. Agreement of decisions in the same patients should be reported when a model moves between measurement systems.

## Data availability

PTB-XL 1.0.3 and PTB-XL+ 1.0.1 are openly available from PhysioNet under Creative Commons Attribution 4.0. No new patient data were collected.

## Code availability

Analysis code, protocol, saved outputs and a verification script accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

This study used publicly available, de-identified data. [AUTHOR TO CONFIRM institutional determination on whether review was required]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote and ran the analysis code, drafted the manuscript and conducted internal critique under the author's direction. A separate AI agent re-implemented the primary analysis from the protocol; this was not verification by a second person. [AUTHOR TO CONFIRM after personal review of the data, code, results and references; the author takes responsibility for the content.]

## References

1. Kligfield P, Badilini F, Rowlandson I, Xue J, Clark E, Devine B, et al. Comparison of automated measurements of electrocardiographic intervals and durations by computer-based algorithms of digital electrocardiographs. American Heart Journal. 2014;167:150-159.e1. https://doi.org/10.1016/j.ahj.2013.10.004

2. Kligfield P, Badilini F, Denjoy I, Babaeizadeh S, Clark E, De Bie J, et al. Comparison of automated interval measurements by widely used algorithms in digital electrocardiographs. American Heart Journal. 2018;200:1-10. https://doi.org/10.1016/j.ahj.2018.02.014

3. Kligfield P, Hancock EW, Helfenbein ED, Dawson EJ, Cook MA, Lindauer JM, et al. Relation of QT Interval Measurements to Evolving Automated Algorithms from Different Manufacturers of Electrocardiographs. The American Journal of Cardiology. 2006;98:88-92. https://doi.org/10.1016/j.amjcard.2006.01.060

4. Willems JL, Arnaud P, van Bemmel JH, Bourdillon PJ, Brohet C, Dalla Volta S, et al. Assessment of the performance of electrocardiographic computer programs with the use of a reference data base. Circulation. 1985;71:523-534. https://doi.org/10.1161/01.cir.71.3.523

5. Luijken K, Groenwold RHH, Van Calster B, Steyerberg EW, van Smeden M. Impact of predictor measurement heterogeneity across settings on the performance of prediction models: A measurement error perspective. Statistics in Medicine. 2019;38:3444-3459. https://doi.org/10.1002/sim.8183

6. Luijken K, Wynants L, van Smeden M, Van Calster B, Steyerberg EW, Groenwold RH, et al. Changing predictor measurement procedures affected the performance of prediction models in clinical examples. Journal of Clinical Epidemiology. 2020;119:7-18. https://doi.org/10.1016/j.jclinepi.2019.11.001

7. Wagner P, Strodthoff N, Bousseljot RD, Kreiseler D, Lunze FI, Samek W, et al. PTB-XL, a large publicly available electrocardiography dataset. Scientific Data. 2020;7:154. https://doi.org/10.1038/s41597-020-0495-6

8. Strodthoff N, Mehari T, Nagel C, Aston PJ, Sundar A, Graff C, et al. PTB-XL+, a comprehensive electrocardiographic feature dataset. Scientific Data. 2023;10:279. https://doi.org/10.1038/s41597-023-02153-8

9. Riley RD, Collins GS. Stability of clinical prediction models developed using statistical or machine learning methods. Biometrical Journal. 2023;65:2200302. https://doi.org/10.1002/bimj.202200302

10. Macfarlane P, Devine B, Clark E. The university of glasgow (Uni-G) ECG analysis program. Computers in Cardiology, 2005. 2005:451-454. https://doi.org/10.1109/cic.2005.1588134

11. Pilia N, Nagel C, Lenis G, Becker S, Dössel O, Loewe A. ECGdeli - An open source ECG delineation toolbox for MATLAB. SoftwareX. 2021;13:100639. https://doi.org/10.1016/j.softx.2020.100639

12. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378. https://doi.org/10.1136/bmj-2023-078378

13. Finlayson SG, Subbaswamy A, Singh K, Bowers J, Kupke A, Zittrain J, et al. The Clinician and Dataset Shift in Artificial Intelligence. New England Journal of Medicine. 2021;385:283-286. https://doi.org/10.1056/nejmc2104626

14. Wong A, Otles E, Donnelly JP, Krumm A, McCullough J, DeTroyer-Cooley O, et al. External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients. JAMA Internal Medicine. 2021;181:1065. https://doi.org/10.1001/jamainternmed.2021.2626

15. Plagwitz L, Vogelsang T, Doldi F, Bickmann L, Fujarski M, Eckardt L, et al. The Necessity of Multiple Data Sources for ECG-Based Machine Learning Models. Studies in Health Technology and Informatics. 2023;302:33-37. https://doi.org/10.3233/shti230059
