---
title: "Same electrocardiogram, different decision: replacing the measurement software beneath a frozen prediction model"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Stable accuracy, unstable decisions: portability of ECG prediction models across measurement software. (2) What changes when an ECG prediction model meets a different vendor's measurements?

**Keywords:** electrocardiography; clinical prediction model; measurement heterogeneity; external validity; reclassification; machine learning

## Abstract

**Background.** Prediction models often use electrocardiogram (ECG) measurements computed by proprietary software that differs between hospitals. We asked how often a frozen model changes its decision when only that software changes.

**Methods.** We used {{results:n/ecg|i}} ECGs from {{results:n/patients|i}} patients in PTB-XL, each measured by two commercial programs (GE Marquette 12SL and Glasgow Uni-G) and one open-source program (ECGDeli). Gradient-boosted models for five diagnostic categories were trained on one program's measurements and applied, unchanged, to the same held-out ECGs measured by the other. The primary outcome was the proportion of ECGs whose decision changed at a threshold set for 90% specificity, minus the proportion that changed when the model was refitted on resampled data.

**Results.** In {{results:n/test|i}} test ECGs, exchanging the two commercial programs lowered mean area under the ROC curve only from {{results:variant_means/lgbm/native/auroc|f3}} to {{results:variant_means/lgbm/substituted/auroc|f3}}. It changed {{results:primary/substitution/est|p1}}% of decisions per diagnosis, against {{results:primary/refit/est|p1}}% with refitting, an excess of {{results:primary/excess/est|p1}} percentage points (95% CI {{results:primary/excess/ci|p1}}); the excess was {{harmonised:excess/est|p1}} points ({{harmonised:excess/ci|p1}}) after feature definitions were aligned more strictly. At least one of five decisions changed in {{supplementary:any_label_unig_to_12sl/substitution|p1}}–{{supplementary:any_label_12sl_to_unig/substitution|p1}}% of ECGs ({{supplementary:any_label_12sl_to_unig/refit|p0}}–{{supplementary:any_label_unig_to_12sl/refit|p0}}% with refitting). After the change, {{results:flip_correct_after_substitution/mean|p0}}% of altered decisions were correct, so gains largely offset losses. New thresholds, score recalibration and feature mapping left {{results:variant_means/lgbm/threshold re-derived/flip|p1}}–{{results:variant_means/lgbm/paired linear map/flip|p1}}% of decisions changed. Substituting ECGDeli, whose features share names but not definitions, changed {{three_algorithms:model=lgbm&source=12sl&target=ecgdeli/flip|p0}}% of decisions.

**Conclusions.** Discrimination and calibration can look preserved after a change of measurement software while individual decisions change. Validation across software should also report decision agreement in the same patients.

## Introduction

An ECG machine does more than draw a tracing. It reports numbers: heart rate, PR interval, QRS duration, QT interval, and the heights of waves in each lead. Clinicians read those numbers, and prediction models are built on them. The numbers are not observed directly. They are estimates made by software that must decide where each wave starts and ends, and manufacturers make those decisions differently.

These differences are well documented. Comparisons of automated programs on the same tracings have found small average differences that grow when the ECG is abnormal, with mean QT differences of up to about 18 ms in patients with congenital long QT syndrome [@klig14; @klig18; @klig06], and evaluations of ECG programs against reference databases date from the 1980s [@will85]. Such studies ask whether the measurements agree. A hospital deploying a prediction model needs to know something else: if our software is not the software the model was built on, will the model make the same decisions about our patients?

General theory gives reason for concern. Luijken and colleagues showed by simulation and in clinical examples that measuring a predictor differently at development and validation can impair calibration and discrimination [@luij19; @luij20]. That work describes performance across a population. Two versions of a model can, however, have the same accuracy while disagreeing about who is at risk, and a clinician meets the disagreement one patient at a time. Whether routine differences between ECG programs produce this pattern is unknown, partly because it is rarely possible to observe the same ECG through several programs.

PTB-XL+ makes it possible. It supplies measurements from three programs for each recording in PTB-XL, a large public ECG collection [@ptbxl; @ptbplus]. We used it to hold everything constant (patient, recording, diagnosis, model and threshold) except the measurement software. Because any refitted model also changes some decisions [@riley], we compared the effect of new software with the effect of simply refitting the model on resampled data.

## Methods

### Data

PTB-XL (version 1.0.3) contains 21,799 ten-second, 12-lead ECGs from 18,869 patients [@ptbxl]. PTB-XL+ (version 1.0.1) adds features extracted by GE Marquette 12SL, the University of Glasgow program (Uni-G) [@unig] and the open-source ECGDeli toolbox [@ecgdeli], under a common naming scheme with consistent units [@ptbplus]. We included every ECG with measurements from all three ({{results:n/ecg|i}} ECGs, {{results:n/patients|i}} patients; four ECGs lacked Uni-G features).

The outcomes were the five PTB-XL diagnostic superclasses: normal ECG, myocardial infarction, ST/T change, conduction disturbance and hypertrophy, derived from the cardiologist statements supplied with the dataset. One ECG can carry several. We used the dataset's own patient-disjoint folds: 1–8 for training ({{results:n/train|i}} ECGs), 9 for setting thresholds and fitting corrections ({{results:n/cal|i}}), and 10 for testing ({{results:n/test|i}} ECGs, {{results:n/test_patients|i}} patients).

### Predictors

For the main comparison of 12SL and Uni-G we used features supplied for both programs under the same name and unit: RR interval, PR interval, P duration, QRS duration and QT interval; P and T axes (as sine and cosine); and the amplitudes of the P, Q, R, S and T waves and of the ST segment in 12 leads. ECGDeli's global intervals are maxima across leads. They share names with the commercial measurements but not definitions, so we treated ECGDeli as a stress test of matching features by name. That analysis used the smaller set available from all three programs (without axes and ST amplitude).

### Models and decisions

The primary model was a gradient-boosted tree classifier (LightGBM) with fixed, untuned settings; an L2-penalised logistic regression was the secondary model. One model was fitted per diagnosis and source program. An ECG was "flagged" if its score exceeded the value giving 90% specificity in fold 9 with the source program. Model and threshold were then frozen and applied to the test ECGs twice: with the source program's measurements and with the other program's.

### Outcomes

The primary outcome was the *substitution change rate*, the proportion of test ECGs whose flagged status differed between the two, averaged over five diagnoses and both directions. As a negative control, we refitted each model on 20 patient-level bootstrap samples of the training data, reset its threshold, and counted changed decisions with the software unchanged (*refit change rate*). The primary contrast was the difference, with 2 percentage points set in advance as the smallest excess of interest.

Secondary outcomes were AUROC, average precision, Brier score, calibration intercept and slope, sensitivity and specificity; whether changed decisions became correct; subgroup results; and substitution of one feature group at a time. We tested five remedies: resetting the threshold, recalibrating the score, mapping each feature by quantiles, mapping each feature by paired linear regression (all fitted on fold 9), and training on both programs' measurements. We also counted disagreement between programs on conventional criteria (QRS ≥120 ms, PR >200 ms, Bazett-corrected QT ≥460 and ≥500 ms, Sokolow–Lyon voltage ≥3.5 mV) in all ECGs for which both programs reported the measurement.

### Statistical analysis

Confidence intervals came from 2,000 bootstrap resamples of test patients, holding models fixed. They describe uncertainty from the test sample and not from model development, which the refit control addresses. There was one primary contrast; everything else is descriptive. The analysis protocol was written and version-controlled before any model was fitted, but was not publicly registered. Analyses added after seeing the results are marked *post hoc*; they include one prompted by independent re-analysis, which showed that two amplitude features did not always describe the same part of a biphasic wave in both programs. Reporting follows TRIPOD+AI [@tripod] where applicable. No model here is proposed for clinical use.

## Results

### Accuracy was preserved, but decisions changed

With the software unchanged, mean area under the receiver operating characteristic curve (AUROC) was {{results:variant_means/lgbm/native/auroc|f3}}. Exchanging the commercial programs reduced it to {{results:variant_means/lgbm/substituted/auroc|f3}} (change {{results:auroc_change/est|s4}}, 95% CI {{results:auroc_change/ci|s4}}). The calibration slope moved from {{results:variant_means/lgbm/native/slope|f2}} to {{results:variant_means/lgbm/substituted/slope|f2}}, specificity from {{results:variant_means/lgbm/native/spec|p1}}% to {{results:variant_means/lgbm/substituted/spec|p1}}%, and sensitivity from {{results:variant_means/lgbm/native/sens|p1}}% to {{results:variant_means/lgbm/substituted/sens|p1}}% (Table 1). By customary validation standards, the model transferred.

Yet {{results:primary/substitution/est|p1}}% of decisions changed per diagnosis (95% CI {{results:primary/substitution/ci|p1}}), compared with {{results:primary/refit/est|p1}}% ({{results:primary/refit/ci|p1}}) after refitting. The excess was {{results:primary/excess/est|p1}} percentage points ({{results:primary/excess/ci|p1}}), and the interval's lower end sits at the 2-point margin we had set as meaningful. Substitution changed more decisions than the average refit for every diagnosis in both directions (Figure 1), most of all for conduction disturbance ({{results:per_label/source=12sl&label=CD/substitution|p1}}% and {{results:per_label/source=unig&label=CD/substitution|p1}}%). Over all five diagnoses together, at least one decision changed in {{supplementary:any_label_12sl_to_unig/substitution|p1}}% of ECGs moving from 12SL to Uni-G and {{supplementary:any_label_unig_to_12sl/substitution|p1}}% in the other direction. Refitting alone changed {{supplementary:any_label_12sl_to_unig/refit|p1}}% and {{supplementary:any_label_unig_to_12sl/refit|p1}}% (*post hoc* comparator).

![**Figure 1. Exchanging commercial measurement software: accuracy and decisions.** (a) AUROC in test ECGs with the original software (grey) and after replacement (orange). (b) Percentage of test ECGs whose decision changed after replacement (orange; bars are 95% confidence intervals) and after refitting the model with software unchanged (grey; bars are the range of 20 refits). Circles, trained on 12SL; squares, trained on Uni-G.](../07_Figures/figure1.png)

### Why accuracy hides the changes

Changes went in both directions. On average {{results:variant_means/lgbm/substituted/up|p1}}% of ECGs became flagged and {{results:variant_means/lgbm/substituted/down|p1}}% became unflagged. After the change, {{results:flip_correct_after_substitution/mean|p0}}% of altered decisions agreed with the reference diagnosis (range over models {{results:flip_correct_after_substitution/range|p0}}%), so new errors only slightly outnumbered corrections. Among ECGs correctly flagged with the original software, {{results:variant_means/lgbm/substituted/flip_tp|p1}}% lost their flag. Predicted risk shifted by at least 10 percentage points in {{results:variant_means/lgbm/substituted/risk10|p1}}% of predictions.

Most changes were in borderline cases (*post hoc*): predictions within 0.05 of the threshold made up {{supplementary:flip_by_distance/<0.05/share|p1}}% of all predictions and {{supplementary:flip_by_distance/<0.05/share_of_flips|p0}}% of changes. Even so, {{supplementary:flip_by_distance/>=0.20/share_of_flips|p0}}% of changes came from predictions at least 0.20 away from it.

### Remedies

Standard corrections did little (Figure 2). Resetting the threshold or recalibrating the score left {{results:variant_means/lgbm/threshold re-derived/flip|p1}}% of decisions changed; quantile mapping left {{results:variant_means/lgbm/quantile mapped/flip|p1}}%; paired linear mapping left {{results:variant_means/lgbm/paired linear map/flip|p1}}% and reduced AUROC further. A model trained from the start on the target program's own measurements disagreed with the original model just as often ({{results:variant_means/lgbm/target-native model/flip|p1}}%). Training on both programs' measurements performed best. It restored AUROC to {{results:variant_means/lgbm/both, target input/auroc|f3}} and lowered the change rate to {{results:variant_means/lgbm/both, target input/flip|p1}}%, an absolute reduction of {{supplementary:reduction_when_trained_on_both/est|p1}} points (95% CI {{supplementary:reduction_when_trained_on_both/ci|p1}}). Most of the disagreement remained.

![**Figure 2. Effect of five remedies.** (a) Percentage of decisions that still differ from the original. The dashed line is the change rate from refitting alone. (b) Mean AUROC; the dashed line is the value with the original software.](../07_Figures/figure2.png)

### Where disagreement comes from

No single feature group was responsible. Replacing only the global intervals changed {{results:group_substitution/Global intervals|p1}}% of decisions, ST amplitude {{results:group_substitution/ST amplitude|p1}}%, QRS amplitudes {{results:group_substitution/QRS amplitudes|p1}}%, T amplitude {{results:group_substitution/T amplitude|p1}}%, P amplitude {{results:group_substitution/P amplitude|p1}}% and axes {{results:group_substitution/P and T axes|p1}}%. Changes were more frequent in patients aged 65 or older ({{results:subgroups/age>=65/substitution|p1}}% versus {{results:subgroups/age<65/substitution|p1}}% in younger patients), but so were changes from refitting ({{results:subgroups/age>=65/refit|p1}}% versus {{results:subgroups/age<65/refit|p1}}%). Rates were similar in men ({{results:subgroups/male/substitution|p1}}%) and women ({{results:subgroups/female/substitution|p1}}%).

The programs' average measurements were close: Uni-G minus 12SL was {{agreement:feature=QRS_Dur_Global&comparison=unig minus 12sl/bias|f1}} ms for QRS duration and {{agreement:feature=QT_Int_Global&comparison=unig minus 12sl/bias|f1}} ms for QT. Scatter was wider, with 95% limits of agreement for QT of {{agreement:feature=QT_Int_Global&comparison=unig minus 12sl/loa_low|f0}} to {{agreement:feature=QT_Int_Global&comparison=unig minus 12sl/loa_high|f0}} ms. Conventional criteria were affected too (Table 2). Of ECGs that either program placed at a corrected QT of 500 ms or more, {{results:criteria/QTc (Bazett) >=500 ms/of_either_positive|p0}}% were placed there by only one. Voltage criteria for hypertrophy were nearly unaffected (κ = {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/kappa|f2}}). 

### How much is a matter of definition?

Some disagreement reflects convention and not measurement. 12SL reported no PR interval in {{supplementary:pr_zero_or_missing/12sl_missing|p1}}% of ECGs, whereas Uni-G always reported one. When a P or T wave had two phases, the shared amplitude feature could refer to different phases in the two programs. We repeated the primary analysis after describing each P and T wave by its positive and negative phases in both programs, and removing P-wave intervals from both whenever either omitted them (*post hoc*). The change rate fell to {{harmonised:substitution/est|p1}}%, against {{harmonised:refit/est|p1}}% with refitting. The excess was {{harmonised:excess/est|p1}} points (95% CI {{harmonised:excess/ci|p1}}), so most, but not all, of the effect persisted, and it can no longer be said to exceed our 2-point margin.

### Same name, different definition

When 12SL measurements were replaced by ECGDeli features with the same names and units, {{three_algorithms:model=lgbm&source=12sl&target=ecgdeli/flip|p0}}% of decisions changed and mean AUROC fell from {{three_algorithms:model=lgbm&source=12sl&target=ecgdeli/auroc_native|f3}} to {{three_algorithms:model=lgbm&source=12sl&target=ecgdeli/auroc_sub|f3}} (Figure 3). Models trained and used with ECGDeli reached {{three_algorithms:model=lgbm&source=ecgdeli&target=12sl/auroc_native|f3}}, so its features were informative but not interchangeable. The global QRS duration was on average {{agreement:feature=QRS_Dur_Global&comparison=ecgdeli minus 12sl/bias|f0}} ms longer than 12SL's.

![**Figure 3. All three programs.** (a) Percentage of decisions changed and (b) mean AUROC, by software used at training (rows) and at deployment (columns). Features common to all three programs; gradient-boosted models.](../07_Figures/figure3.png)

### Robustness

Logistic regression was less accurate but showed the same pattern (change rate {{results:primary_logit/substitution/est|p1}}%, AUROC {{results:variant_means/logit/native/auroc|f3}} to {{results:variant_means/logit/substituted/auroc|f3}}). At a threshold giving 90% sensitivity, substitution changed {{results:sens90/substitution/est|p1}}% of decisions and refitting {{results:sens90/refit/est|p1}}% (excess {{results:sens90/excess/est|p1}} points, {{results:sens90/excess/ci|p1}}). When each of the ten folds served in turn as the test set, the excess was {{rotation_summary:excess_mean|p1}} points on average (range {{rotation_summary:excess_range|p1}}).

**Table 1. Performance of gradient-boosted models with the original software, after replacement, and after each remedy.** Means over five diagnoses and both directions of exchange, {{results:n/test|i}} test ECGs.

| | Decisions changed, % | AUROC | Average precision | Brier score | Calibration slope | Sensitivity, % | Specificity, % |
|---|---|---|---|---|---|---|---|
| Original software | – | {{results:variant_means/lgbm/native/auroc|f3}} | {{results:variant_means/lgbm/native/ap|f3}} | {{results:variant_means/lgbm/native/brier|f3}} | {{results:variant_means/lgbm/native/slope|f2}} | {{results:variant_means/lgbm/native/sens|p1}} | {{results:variant_means/lgbm/native/spec|p1}} |
| Replaced, no action | {{results:variant_means/lgbm/substituted/flip|p1}} | {{results:variant_means/lgbm/substituted/auroc|f3}} | {{results:variant_means/lgbm/substituted/ap|f3}} | {{results:variant_means/lgbm/substituted/brier|f3}} | {{results:variant_means/lgbm/substituted/slope|f2}} | {{results:variant_means/lgbm/substituted/sens|p1}} | {{results:variant_means/lgbm/substituted/spec|p1}} |
| New threshold | {{results:variant_means/lgbm/threshold re-derived/flip|p1}} | {{results:variant_means/lgbm/threshold re-derived/auroc|f3}} | {{results:variant_means/lgbm/threshold re-derived/ap|f3}} | {{results:variant_means/lgbm/threshold re-derived/brier|f3}} | {{results:variant_means/lgbm/threshold re-derived/slope|f2}} | {{results:variant_means/lgbm/threshold re-derived/sens|p1}} | {{results:variant_means/lgbm/threshold re-derived/spec|p1}} |
| Recalibrated score | {{results:variant_means/lgbm/score recalibrated/flip|p1}} | {{results:variant_means/lgbm/score recalibrated/auroc|f3}} | {{results:variant_means/lgbm/score recalibrated/ap|f3}} | {{results:variant_means/lgbm/score recalibrated/brier|f3}} | {{results:variant_means/lgbm/score recalibrated/slope|f2}} | {{results:variant_means/lgbm/score recalibrated/sens|p1}} | {{results:variant_means/lgbm/score recalibrated/spec|p1}} |
| Quantile mapping | {{results:variant_means/lgbm/quantile mapped/flip|p1}} | {{results:variant_means/lgbm/quantile mapped/auroc|f3}} | {{results:variant_means/lgbm/quantile mapped/ap|f3}} | {{results:variant_means/lgbm/quantile mapped/brier|f3}} | {{results:variant_means/lgbm/quantile mapped/slope|f2}} | {{results:variant_means/lgbm/quantile mapped/sens|p1}} | {{results:variant_means/lgbm/quantile mapped/spec|p1}} |
| Paired linear mapping | {{results:variant_means/lgbm/paired linear map/flip|p1}} | {{results:variant_means/lgbm/paired linear map/auroc|f3}} | {{results:variant_means/lgbm/paired linear map/ap|f3}} | {{results:variant_means/lgbm/paired linear map/brier|f3}} | {{results:variant_means/lgbm/paired linear map/slope|f2}} | {{results:variant_means/lgbm/paired linear map/sens|p1}} | {{results:variant_means/lgbm/paired linear map/spec|p1}} |
| Trained on both\* | {{results:variant_means/lgbm/both, target input/flip|p1}} | {{results:variant_means/lgbm/both, target input/auroc|f3}} | {{results:variant_means/lgbm/both, target input/ap|f3}} | {{results:variant_means/lgbm/both, target input/brier|f3}} | {{results:variant_means/lgbm/both, target input/slope|f2}} | {{results:variant_means/lgbm/both, target input/sens|p1}} | {{results:variant_means/lgbm/both, target input/spec|p1}} |

\*Changed decisions are counted against the same jointly trained model given the source program's measurements.

**Table 2. Conventional ECG criteria under two commercial programs, up to {{results:n/ecg|i}} ECGs.** ECGs are included where both programs reported the measurement.

| Criterion | ECGs | Met, 12SL, % | Met, Uni-G, % | Programs disagree, % (95% CI) | Only one program positive, % of those positive by either | κ |
|---|---|---|---|---|---|---|
| QRS ≥120 ms | {{results:criteria/QRS duration >=120 ms/n|i}} | {{results:criteria/QRS duration >=120 ms/pos_12sl|p1}} | {{results:criteria/QRS duration >=120 ms/pos_unig|p1}} | {{results:criteria/QRS duration >=120 ms/discordant|p1}} ({{results:criteria/QRS duration >=120 ms/ci|p1}}) | {{results:criteria/QRS duration >=120 ms/of_either_positive|p0}} | {{results:criteria/QRS duration >=120 ms/kappa|f2}} |
| PR >200 ms | {{results:criteria/PR interval >200 ms/n|i}} | {{results:criteria/PR interval >200 ms/pos_12sl|p1}} | {{results:criteria/PR interval >200 ms/pos_unig|p1}} | {{results:criteria/PR interval >200 ms/discordant|p1}} ({{results:criteria/PR interval >200 ms/ci|p1}}) | {{results:criteria/PR interval >200 ms/of_either_positive|p0}} | {{results:criteria/PR interval >200 ms/kappa|f2}} |
| QTc ≥460 ms | {{results:criteria/QTc (Bazett) >=460 ms/n|i}} | {{results:criteria/QTc (Bazett) >=460 ms/pos_12sl|p1}} | {{results:criteria/QTc (Bazett) >=460 ms/pos_unig|p1}} | {{results:criteria/QTc (Bazett) >=460 ms/discordant|p1}} ({{results:criteria/QTc (Bazett) >=460 ms/ci|p1}}) | {{results:criteria/QTc (Bazett) >=460 ms/of_either_positive|p0}} | {{results:criteria/QTc (Bazett) >=460 ms/kappa|f2}} |
| QTc ≥500 ms | {{results:criteria/QTc (Bazett) >=500 ms/n|i}} | {{results:criteria/QTc (Bazett) >=500 ms/pos_12sl|p1}} | {{results:criteria/QTc (Bazett) >=500 ms/pos_unig|p1}} | {{results:criteria/QTc (Bazett) >=500 ms/discordant|p1}} ({{results:criteria/QTc (Bazett) >=500 ms/ci|p1}}) | {{results:criteria/QTc (Bazett) >=500 ms/of_either_positive|p0}} | {{results:criteria/QTc (Bazett) >=500 ms/kappa|f2}} |
| Sokolow–Lyon ≥3.5 mV | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/n|i}} | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/pos_12sl|p1}} | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/pos_unig|p1}} | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/discordant|p1}} ({{results:criteria/Sokolow-Lyon voltage >=3.5 mV/ci|p1}}) | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/of_either_positive|p0}} | {{results:criteria/Sokolow-Lyon voltage >=3.5 mV/kappa|f2}} |

## Discussion

Two commercial programs measured the same ECGs, and a frozen model reached similar accuracy with either. It did not reach the same decisions. About one decision in eighteen changed per diagnosis, roughly 1.7 times as many as when the model was refitted on resampled data. A validation study reporting only AUROC and calibration would have concluded that the software made no practical difference.

The explanation is simple. The programs differ little on average and scatter around one another in individual recordings. Average differences produce miscalibration, which validation detects and recalibration repairs. Scatter moves patients across the threshold in both directions, creating errors and corrections in similar numbers. That is also why remedies failed: thresholds, recalibration and feature mapping correct averages, and here there was little average error to correct. Joint training, which teaches a model how measurements vary, helped only modestly.

The finding is consistent with work on heterogeneous predictor measurement [@luij19; @luij20] but shifts attention from population performance to individual decisions, and it parallels evidence that refitted models can disagree about individuals while performing equally well [@riley]. It bears on concerns about clinical models that weaken or drift after deployment [@finl; @wong]: a software upgrade could alter patients' classifications while leaving monitored accuracy intact. Such upgrades are not minor events: in an earlier paired comparison, moving to a manufacturer's newer software changed mean QT by 12 to 24 ms, more than the difference between manufacturers [@klig06].

How much this matters depends on use. The excess over refitting was {{results:primary/excess/est|p1}} points, and {{harmonised:excess/est|p1}} after feature definitions were aligned more strictly. Both are close to the smallest effect we had defined as meaningful, and most changes involved borderline predictions for which either decision is defensible. For population screening the effect may be tolerable. It is harder to dismiss where the software changes between a patient's visits, because a new flag might reflect the machine and not the heart. The disagreement about severe QT prolongation makes the same point without any machine learning, though Bazett correction exaggerates it at fast heart rates.

ECGDeli shows a separate and avoidable hazard. Its features passed a check of names and units and still wrecked performance, because the definitions differed. This is a property of our deliberately naive substitution, not a fault of ECGDeli. Subtler versions affected the commercial pair, in biphasic waves and unreported PR intervals. Data standards that harmonise names and units do not by themselves guarantee that a model input means the same thing.

We suggest three practices. Developers of models that use derived ECG measurements should name the program and version. Validation in a new software environment should include, where possible, a set of recordings processed by both programs, reporting the proportion of changed decisions beside a refit benchmark. Institutions changing ECG software should treat the change as a modification of every model downstream of it.

### Limitations

All ECGs come from one archive, with recording dates from 1984 to 2001, and we studied three programs at the versions fixed by PTB-XL+; newer releases may agree better or worse. Diagnostic labels are cardiologist statements, some made with automated reports in view, and are not clinical outcomes. The task, classifying diagnoses visible on the ECG, is a convenient test case and not a deployed product, so change rates for risk models in use may differ. Models that read the raw waveform avoid this problem, although not other site and device effects [@plag]. The refit control measures one kind of model instability; other benchmarks would give different excesses. Feature definitions were aligned from public documentation, and residual mismatches may remain. Our intervals condition on the fitted models. Finally, we cannot say which program was right in any given ECG.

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

{{REFERENCES}}
