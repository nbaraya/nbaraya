---
title: "How many real patients is synthetic data worth? Augmentation of small clinical datasets measured on a real-patient scale"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) The real-patient equivalent of synthetic records in clinical risk prediction. (2) Synthetic augmentation, tuning and class balancing in small clinical datasets: a resampling study.

**Keywords:** synthetic data; data augmentation; clinical prediction models; sample size; class imbalance; calibration

## Abstract

**Objective.** To estimate how many additional real patients would give the same discrimination as adding synthetic patients, when the generator has seen only the available patients.

**Methods.** We used two public datasets: in-hospital death in intensive care (12,000 patients) and 30-day readmission in diabetes ({{flow:diabetes/analysed|i}}). Forty random training sets of 500 real patients were augmented with 2,500 records from sequential trees fitted to the same 500. Logistic regression and gradient boosting were tuned by cross-validation on real patients. The real-patient equivalent was read from the learning curve of tuned real-only models, on fixed test patients.

**Results.** At full weight, the equivalents (95% CI) were {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/two_hi|i}}) and {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_hi|i}}) patients for death, and {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5/two_hi|i}}) and {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_hi|i}}) for readmission (logistic, boosting). Two met the criterion for no useful gain, two were inconclusive. At weight 0.1, a planned secondary analysis, they were {{summary:cart5w/auc/min500|i}} to {{summary:cart5w/auc/max500|i}}, with every interval above zero; 40 new training sets agreed. SMOTE and a Gaussian copula cost real patients in most settings. For untuned logistic models, tuning gained more than adding synthetic data. Records from a generator fitted to other real patients were worth {{summary:external5/auc/min500|i}} to {{summary:external5/auc/max500|i}}.

**Conclusion.** Synthetic records did not dependably replace real patients at full weight. Used lightly, 2,500 of them were worth roughly 50 to 180 real patients. Both datasets are old and public, and no person has yet verified the analysis.

## Introduction

Many clinical prediction models are developed with too few patients [@riley]. Generating synthetic patients from the available ones is an attractive remedy, and it is often reported to help. In seven small health datasets, augmentation raised the area under the receiver operating characteristic curve (AUROC) by 4% to 43% in relative terms [@liu]. Gains have also been reported for readmission and for mortality in under-represented groups [@brothers; @perets].

There is a reason for doubt. A generator fitted to 500 patients knows nothing that those 500 patients do not contain. Its records can still help, because adding noisy or model-based records acts as regularization [@bishop], or as a prior distribution in the statistical sense [@huang]. But then the fair comparison is a model whose regularization has been tuned. For the related problem of class imbalance, oversampling has repeatedly failed to improve discrimination, and it distorts predicted risks [@goorbergh; @tipping]. One study found better AUROC but also poor calibration [@welvaars]. Recent theory for deep networks and for imbalanced data also finds that generated records can help or harm [@gendeep; @synaug].

A second difficulty is scale. A gain of 0.01 in AUROC means little to someone deciding whether to recruit more patients. The natural question is: how many real patients would have done the same? This measure is not new. It has been used for image augmentation, as "effective extra samples" [@geiping], and for language-model prompts [@scao]. We did not find it applied to synthetic patient records.

We therefore measured the real-patient equivalent of synthetic records in two clinical prediction tasks. The comparison was with tuned models, and controls showed whether the measure itself works.

## Materials and Methods

### Protocol

An internal protocol was written, dated and committed to version control before the main run. It is not a public registration. It was not blind: four small feasibility runs per dataset, using pool patients only, had already suggested little gain at full weight. An early timing run by mistake produced predictions for test patients. They were deleted without calculating any result. Analyses added later are marked *post hoc*.

### Data

The *intensive care* data came from the PhysioNet/Computing in Cardiology Challenge 2012 [@goldberger]: 34 predictors from the first 48 hours and in-hospital death ({{flow:icu/event_rate|p1}}%). Challenge sets a and b (8,000 patients) formed the pool, and set c (4,000; {{flow:icu/test_events|i}} deaths) the test set.

The *diabetes* data covered 130 US hospitals from 1999 to 2008 [@strack]. We kept the first encounter of each patient, so that no patient could appear twice, and removed {{flow:diabetes/died_or_hospice|i}} who died or were discharged to hospice, because readmission is impossible or has a different meaning for them. The outcome was readmission within 30 days ({{flow:diabetes/event_rate|p1}}%), with 22 predictors. A random 20,000 patients formed the test set ({{flow:diabetes/test_events|i}} events) and {{flow:diabetes/pool|i}} the pool.

### Design

One draw was one random order of the pool. Its first *n* patients were the real training set. The learning curve used *n* from 150 to 5,000 (14,000 for diabetes), and augmentation was studied at 200, 500, 1,000 and 2,000. There were 40 draws per dataset.

We compared:

- *Record generators:* sequential classification and regression trees, in the manner of synthpop [@nowok], with the outcome generated first; and a Gaussian copula. Each added 5*n* records. Variants were *n* records, the outcome generated last, and a weight of 0.1 per synthetic record or a weight (0, 0.1 or 1) chosen by cross-validation.
- *Class balancing:* class weights, SMOTE [@chawla] with categories decided by majority or copied from a parent record, and synthetic events only.
- *Duplication* of real records, 5*n*.
- *Controls:* the tree generator fitted to other real patients (3,000 or 10,000), which should be worth many real patients; synthetic records with shuffled outcomes, which should do harm; and *n* further real patients, whose equivalent should be about *n*.

We did not test a neural generator, for lack of computing capacity.

### Models

Ridge logistic regression was tuned over 13 penalties and gradient boosting (LightGBM) over 12 settings, by five-fold cross-validation. Validation folds contained only real patients, and every generator was refitted inside each fold. The criterion was log loss after a single shift of the intercept, so that methods which change the event rate were not penalized for that alone. The same shift, estimated without test patients, gave the recalibrated predictions. "Default" models were logistic regression with almost no penalty and LightGBM with standard settings.

### Real-patient equivalent

The primary quantity was *n*\* − *n*, where *n*\* is the size at which the mean AUROC of tuned real-only models equals that of the augmented model. Negative values mean that synthetic data cost real patients. The curve was made monotone and interpolated on the log scale. Outside the curve we give bounds and never extrapolate. The four primary results were for *n* = 500 with 2,500 tree-generated records, tuned, in two datasets and two learners. We chose AUROC because balancing methods shift all risks, which AUROC ignores; log loss after the shift was the main sensitivity analysis.

The protocol fixed the reading: a lower confidence limit above 0 means worth real patients; an upper limit below 0, a cost; otherwise an upper limit below 100 means no useful gain; anything else is inconclusive.

### Uncertainty

Intervals come from 1,000 bootstrap replicates that resampled draws and, crossed with them, test patients. All draws share one test set and one finite pool, so they are not independent of these. Intensive care draws overlap heavily at large *n*. There were no hypothesis tests. Many secondary cells are shown without adjustment for multiplicity.

### Post hoc analyses and checks

Because the lightly weighted records did better than we expected, we repeated that comparison in 40 new draws, against alternatives without synthetic data: the average of the two tuned models, and the tuning setting that was best on the test patients. A second program, written by the same AI system without the study's code, recalculated the primary results, refitted models with scikit-learn, and rebuilt the logistic comparisons with its own tree generator. **No person has verified the analysis.** Reporting follows the parts of TRIPOD+AI that apply [@tripod].

## Results

### Does the scale work?

The learning curves rose at every step, so no smoothing was needed (Figure 1). Adding 500 real patients was measured as {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/two_hi|i}}) and {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/two_hi|i}}) patients for death, and {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=fresh1/two_hi|i}}) and {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=fresh1/two_hi|i}}) for readmission. Over all 16 combinations of dataset, learner and *n*, the interval included the true number in {{summary:fresh1/covered|i}}; the ratio of measured to true ranged from {{summary:fresh1/ratio_min|f2}} to {{summary:fresh1/ratio_max|f2}}. The scale is therefore right in order of magnitude, but not to better than about a third.

The controls behaved as expected. Records from a generator fitted to other real patients were worth {{summary:external5/auc/min500|i}} to {{summary:external5/auc/max500|i}} patients at *n* = 500. Shuffled outcomes cost patients in all 16 combinations.

![**Figure 1. Learning curves and augmented models.** Mean AUROC over 40 draws; shading, 95% interval for the tuned curve. The vertical scales differ.](../07_Figures/figure1.png)

### Primary result

Adding 2,500 synthetic patients to 500 real ones changed AUROC by less than 0.01 in every case (Table 1). The upper limits exclude a gain of 100 patients for boosted models of death and logistic models of readmission. The other two results are inconclusive. Log loss gave a similar picture, except that boosted models of readmission gained {{equivalence:dataset=diabetes&metric=logloss_c&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/extra|i}} ({{equivalence:dataset=diabetes&metric=logloss_c&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_lo|i}} to {{equivalence:dataset=diabetes&metric=logloss_c&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5/two_hi|i}}) patients. Over all four sizes, results at full weight were mixed: of 16 intervals for AUROC, {{summary:cart5/auc/above0|i}} lay above zero and {{summary:cart5/auc/below0|i}} below.

**Table 1. Real-patient equivalent of 2,500 synthetic patients added to 500 real ones**

| Outcome, learner | AUROC, 500 real | AUROC, plus 2,500 synthetic | Real-patient equivalent (95% CI) | 98.75% CI | Reading fixed in advance |
|---|---|---|---|---|---|
| ICU death, logistic | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/auc|f3}} | {{results:primary/icu_lr/extra|i}} ({{results:primary/icu_lr/two_lo|i}} to {{results:primary/icu_lr/two_hi|i}}) | {{results:primary/icu_lr/two_bonf_lo|i}} to {{results:primary/icu_lr/two_bonf_hi|i}} | Inconclusive |
| ICU death, boosting | {{performance:dataset=icu&learner=gb&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=icu&learner=gb&tune=tuned&n=500&method=cart5/auc|f3}} | {{results:primary/icu_gb/extra|i}} ({{results:primary/icu_gb/two_lo|i}} to {{results:primary/icu_gb/two_hi|i}}) | {{results:primary/icu_gb/two_bonf_lo|i}} to {{results:primary/icu_gb/two_bonf_hi|i}} | No useful gain |
| Diabetes readmission, logistic | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/auc|f3}} | {{results:primary/diabetes_lr/extra|i}} ({{results:primary/diabetes_lr/two_lo|i}} to {{results:primary/diabetes_lr/two_hi|i}}) | {{results:primary/diabetes_lr/two_bonf_lo|i}} to {{results:primary/diabetes_lr/two_bonf_hi|i}} | No useful gain |
| Diabetes readmission, boosting | {{performance:dataset=diabetes&learner=gb&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=diabetes&learner=gb&tune=tuned&n=500&method=cart5/auc|f3}} | {{results:primary/diabetes_gb/extra|i}} ({{results:primary/diabetes_gb/two_lo|i}} to {{results:primary/diabetes_gb/two_hi|i}}) | {{results:primary/diabetes_gb/two_bonf_lo|i}} to {{results:primary/diabetes_gb/two_bonf_hi|i}} | Inconclusive |

*CI, confidence interval; the 98.75% intervals allow for four primary results.*

### Lightly weighted synthetic records

With a weight of 0.1, so that 2,500 synthetic records count as 250, the equivalent at *n* = 500 was {{summary:cart5w/auc/min500|i}} to {{summary:cart5w/auc/max500|i}} patients, and all four intervals were above zero (Table 2, Figure 2). Over all sizes, {{summary:cart5w/auc/above0|i}} of 16 intervals were above zero, with a median of {{summary:cart5w/auc/ratio_median|p0}}% of *n*. The changes in AUROC were small: {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/diff|s3}} to {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/diff|s3}} at *n* = 500. Choosing the weight by cross-validation gave {{summary:cartcv/auc/min500|i}} to {{summary:cartcv/auc/max500|i}} patients, less than the fixed weight in three of the four settings.

*Post hoc*, the gain appeared again in 40 new draws. It was not simple shrinkage: the same records with shuffled outcomes cost patients in three settings and had no clear effect in the fourth. For logistic regression the estimates were also higher than those for the best single penalty chosen on the test patients, clearly so for death; for readmission the intervals overlapped.

Synthetic data were not the only way to get there. Averaging the tuned logistic and boosted models, with no synthetic data, was worth far more to the boosted models ({{posthoc:icu/gb/average/extra|i}} and {{posthoc:diabetes/gb/average/extra|i}} patients), and about the same to the logistic model of death. For the logistic model of readmission the average was worse. Adding lightly weighted records to both members of the average raised its AUROC by a further {{posthoc:icu/cart5w_added_to_average/diff|f3}} (95% CI {{posthoc:icu/cart5w_added_to_average/ci|f3}}) for death and {{posthoc:diabetes/cart5w_added_to_average/diff|f3}} ({{posthoc:diabetes/cart5w_added_to_average/ci|f3}}) for readmission.

**Table 2. Real-patient equivalent (95% CI) of 2,500 synthetic records with weight 0.1, and of alternatives, at *n* = 500**

| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Planned arm, 40 main draws | {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/two_hi|i}}) | {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/two_hi|i}}) | {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5w/two_hi|i}}) | {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cart5w/two_hi|i}}) |
| Same, weight chosen by cross-validation | {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/two_hi|i}}) | {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/two_hi|i}}) | {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cartcv/two_hi|i}}) | {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/extra|i}} ({{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/two_lo|i}} to {{equivalence:dataset=diabetes&metric=auc&learner=gb&reference=tuned&tune=tuned&n=500&method=cartcv/two_hi|i}}) |
| ***Post hoc*, 40 new draws** | | | | |
| Weight 0.1 | {{posthoc:icu/lr/cart5w/extra|i}} ({{posthoc:icu/lr/cart5w/ci|i}}) | {{posthoc:icu/gb/cart5w/extra|i}} ({{posthoc:icu/gb/cart5w/ci|i}}) | {{posthoc:diabetes/lr/cart5w/extra|i}} ({{posthoc:diabetes/lr/cart5w/ci|i}}) | {{posthoc:diabetes/gb/cart5w/extra|i}} ({{posthoc:diabetes/gb/cart5w/ci|i}}) |
| Weight 0.1, synthetic outcomes shuffled | {{posthoc:icu/lr/shuffled_w/extra|i}} ({{posthoc:icu/lr/shuffled_w/ci|i}}) | {{posthoc:icu/gb/shuffled_w/extra|i}} ({{posthoc:icu/gb/shuffled_w/ci|i}}) | {{posthoc:diabetes/lr/shuffled_w/extra|i}} ({{posthoc:diabetes/lr/shuffled_w/ci|i}}) | {{posthoc:diabetes/gb/shuffled_w/extra|i}} ({{posthoc:diabetes/gb/shuffled_w/ci|i}}) |
| No synthetic data: penalty or tree setting best on test patients | {{posthoc:icu/lr/oracle/extra|i}} ({{posthoc:icu/lr/oracle/ci|i}}) | {{posthoc:icu/gb/oracle/extra|i}} ({{posthoc:icu/gb/oracle/ci|i}}) | {{posthoc:diabetes/lr/oracle/extra|i}} ({{posthoc:diabetes/lr/oracle/ci|i}}) | {{posthoc:diabetes/gb/oracle/extra|i}} ({{posthoc:diabetes/gb/oracle/ci|i}}) |
| No synthetic data: average of the two real-only models | {{posthoc:icu/lr/average/extra|i}} ({{posthoc:icu/lr/average/ci|i}}) | {{posthoc:icu/gb/average/extra|i}} ({{posthoc:icu/gb/average/ci|i}}) | {{posthoc:diabetes/lr/average/extra|i}} ({{posthoc:diabetes/lr/average/ci|i}}) | {{posthoc:diabetes/gb/average/extra|i}} ({{posthoc:diabetes/gb/average/ci|i}}) |

![**Figure 2. Real-patient equivalents of all methods at *n* = 500, tuned models.** Bars, 95% intervals. Dotted line, the correct value for 500 further real patients. Open circles and arrowheads mark values beyond the end of the learning curve.](../07_Figures/figure2.png)

### Other methods

The Gaussian copula was harmful, with intervals below zero in {{summary:copula5/auc/below0|i}} of 16 combinations. SMOTE with majority categories was below zero in {{summary:smote/auc/below0|i}}, and with parent categories in {{summary:smotep/auc/below0|i}}. Class weights never gave an interval above zero. Synthetic events alone did so {{summary:cartbal/auc/above0|i}} time in 16. The order of generation mattered: with the outcome generated last, the equivalent in the logistic model of death was {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5last/extra|i}} ({{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5last/two_lo|i}} to {{equivalence:dataset=icu&metric=auc&learner=lr&reference=tuned&tune=tuned&n=500&method=cart5last/two_hi|i}}).

Balancing also distorted risk (Table 3). Before the intercept shift, balanced models predicted a mean risk of {{summary:balanced_mean_pred/0|p0}}% to {{summary:balanced_mean_pred/1|p0}}% for death and {{summary:balanced_mean_pred/2|p0}}% to {{summary:balanced_mean_pred/3|p0}}% for readmission, against {{flow:icu/event_rate|p0}}% and {{flow:diabetes/event_rate|p0}}% observed. The shift corrected the mean. Precision at 80% sensitivity rose by more than about one percentage point only for death, and only when more real patients were used, directly or through the generator; the copula lowered it.

**Table 3. Performance of tuned logistic regression at *n* = 500**

| | AUROC | PPV at 80% sensitivity, % | Calibration slope, median | Mean predicted risk, % | After shift, % | Log loss after shift |
|---|---|---|---|---|---|---|
| **ICU death, logistic** | | | | | | |
| Real only | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=real/logloss_c|f3}} |
| Trees, 2,500 | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5/logloss_c|f3}} |
| Trees, 2,500, weight 0.1 | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cart5w/logloss_c|f3}} |
| Gaussian copula, 2,500 | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=copula5/logloss_c|f3}} |
| Class weights | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=weight/logloss_c|f3}} |
| SMOTE, parent category | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=smotep/logloss_c|f3}} |
| Trees, events only | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=cartbal/logloss_c|f3}} |
| Trees fitted to other patients | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=external5/logloss_c|f3}} |
| 500 further real patients | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/auc|f3}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/ppv80|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/slope_median|f2}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/mean_pred|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/mean_pred_c|p1}} | {{performance:dataset=icu&learner=lr&tune=tuned&n=500&method=fresh1/logloss_c|f3}} |
| **Diabetes readmission, logistic** | | | | | | |
| Real only | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=real/logloss_c|f3}} |
| Trees, 2,500 | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5/logloss_c|f3}} |
| Trees, 2,500, weight 0.1 | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cart5w/logloss_c|f3}} |
| Gaussian copula, 2,500 | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=copula5/logloss_c|f3}} |
| Class weights | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=weight/logloss_c|f3}} |
| SMOTE, parent category | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=smotep/logloss_c|f3}} |
| Trees, events only | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=cartbal/logloss_c|f3}} |
| Trees fitted to other patients | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=external5/logloss_c|f3}} |
| 500 further real patients | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/auc|f3}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/ppv80|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/slope_median|f2}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/mean_pred|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/mean_pred_c|p1}} | {{performance:dataset=diabetes&learner=lr&tune=tuned&n=500&method=fresh1/logloss_c|f3}} |

*PPV, positive predictive value (precision). Means over 40 draws unless stated. "After shift" uses the intercept shift estimated by cross-validation. Results for boosting are in the supplement.*

### Tuning compared with synthetic data

For default logistic regression, synthetic data looked useful: at *n* = 500 the gain was worth {{summary:default500/icu_lr/synthetic/extra|i}} and {{summary:default500/diabetes_lr/synthetic/extra|i}} patients on the learning curve of default models. Tuning the penalty, with no synthetic data, was worth {{summary:default500/icu_lr/tuning/extra|i}} and {{summary:default500/diabetes_lr/tuning/extra|i}} (Figure 3). For default boosting, synthetic data at full weight did not help at *n* = 500, whereas tuning did.

![**Figure 3. Synthetic data and tuning.** Change in AUROC from adding 5*n* tree-generated records or from tuning. Filled symbols are compared with default real-only models, open symbols with tuned real-only models. Bars, 95% intervals; the vertical scales differ.](../07_Figures/figure3.png)

### Choosing the best method on the test set

If we had tried seven synthetic methods and, in each draw, reported the one with the best test AUROC, the apparent gain in boosted models of readmission would have been {{results:selection/diabetes/gb_500/best_on_test/diff|f3}} at *n* = 500, positive in {{results:selection/diabetes/gb_500/best_on_test/positive|p0}}% of draws. Choosing by cross-validation among the same methods and the real-only model gave {{results:selection/diabetes/gb_500/chosen_by_cv/diff|s3}} (95% CI {{results:selection/diabetes/gb_500/chosen_by_cv/ci|f3}}). For logistic models of readmission, choice on the test set gave {{results:selection/diabetes/lr_500/best_on_test/diff|s3}} and choice by cross-validation {{results:selection/diabetes/lr_500/chosen_by_cv/diff|s3}}.

### Checks

The second program reproduced the four primary estimates, and its interval limits, from an exact AUROC bootstrap with 200 replicates, differed by at most {{summary:independent_max_limit_diff|i}} patients. Sixty logistic models refitted with scikit-learn had the same AUROC to five decimals. With its own generator and folds, it found equivalents of {{independent:C/icu/extra|i}} (death) and {{independent:C/diabetes/extra|i}} (readmission) for logistic regression at full weight, and {{independent:C/icu/weighted_extra|i}} and {{independent:C/diabetes/weighted_extra|i}} at weight 0.1. All {{known:cases|i}} constructed cases passed.

## Discussion

Five synthetic patients for every real one did not dependably replace any real patients. When the same records were given one tenth of the weight of a real patient, they did have value: something like 50 to 180 real patients for 500 real and 2,500 synthetic. One real patient was then worth roughly 14 to 50 synthetic ones. A generator that had seen other real patients did far better, which shows where the value comes from.

Our expectation was that any gain would vanish once regularization was tuned. That was largely true at full weight and not true at low weight. This does not mean that synthetic records contain new information. They carry the assumptions of the generator, here that each variable depends on a few others through splits, and they pull the prediction model toward them. This is how a prior distribution works, and synthetic records have been proposed for exactly that purpose [@huang]. Weighting is known to matter when real and surrogate data are combined, and even unrelated data can reduce error through shrinkage [@jain]. The copula shows the other side: a generator with unsuitable assumptions does harm.

The gain should be kept in proportion. The largest change in AUROC at low weight was about 0.01 at *n* = 500. A plain average of two models did better in the boosted models. Whoever has 500 patients should first tune the model, then consider averaging, and only then lightly weighted synthetic records. Class balancing gave nothing in discrimination and distorted the risks, in line with earlier work [@goorbergh; @tipping].

Our results differ from the more favorable reports partly because of the comparison. In one study's applications to seven small datasets, the reported amount of synthetic data was the one with the highest AUROC over the outer test folds [@liu]. In another, it was chosen on 10,000 real validation patients, many more than were available for training [@huet]. In our data, choosing among seven methods on the test set created apparent gains that honest selection did not deliver. The second of those studies also found that sampling with replacement did as well as synthetic data for one type of model. A benchmark outside medicine likewise found little evidence of benefit [@manousakas].

The real-patient scale has practical use. It can be compared directly with the cost of recruitment, and it has a built-in test: add real patients and see whether they are counted correctly. That test showed errors of up to about a third here, a warning against reading any such number too precisely.

### Limitations

We studied two public datasets, one with weak predictors, and both 15 or more years old. Generators were limited to trees and a copula; neural and pretrained generators may do better, although a pretrained one brings in outside information, as our positive control did. The weight of 0.1 was a single value fixed in advance, not an optimum. The predictors were few (36 and 54 columns after coding), and results may differ in high-dimensional data.

New draws are not a new population: they shared the test patients and the pool with the main run. The lightly weighted arm was planned as a secondary analysis, and it became prominent because it succeeded. It needs confirmation in other datasets. Two of the four primary results were inconclusive. Tuned penalties are themselves unstable in small samples [@sinkovec; @rileypen], which limits every method here, including the reference. Intervals in intensive care are probably too narrow at large *n*, because the draws overlap. The same AI system wrote both programs.

## Conclusion

Synthetic patients generated from the same small sample did not dependably substitute for real ones at full weight. At a tenth of the weight they gave a small, repeatable gain, less than or similar to what tuning or model averaging offers in most settings. Studies of augmentation should compare with tuned models, choose the amount without test patients, and state the gain in real patients.

## Data availability

Both datasets are public: UCI Machine Learning Repository, dataset 296, and PhysioNet, Challenge 2012, version 1.0.0. Per-draw results accompany this manuscript; patient records are not redistributed.

## Code availability

All code, the protocol and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study used only public, de-identified data. [AUTHOR TO CONFIRM institutional requirements]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. No language model generated the synthetic patients. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

{{REFERENCES}}
