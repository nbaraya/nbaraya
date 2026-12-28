---
title: "How many real patients is synthetic data worth? Augmentation of small clinical datasets measured on a real-patient scale"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) The real-patient equivalent of synthetic records in clinical risk prediction. (2) Synthetic augmentation, tuning and class balancing in small clinical datasets: a resampling study.

**Keywords:** synthetic data; data augmentation; clinical prediction models; sample size; class imbalance; calibration

## Abstract

**Objective.** To estimate how many additional real patients would give the same discrimination as adding synthetic patients, when the generator has seen only the available patients.

**Methods.** We used two public datasets: in-hospital death in intensive care (12,000 patients) and 30-day readmission in diabetes (69,973). Forty random training sets of 500 real patients were augmented with 2,500 records from sequential trees fitted to the same 500. Logistic regression and gradient boosting were tuned by cross-validation on real patients. The real-patient equivalent was read from the learning curve of tuned real-only models, on fixed test patients.

**Results.** At full weight, the equivalents (95% CI) were 56 (−47 to 177) and −66 (−153 to 34) patients for death, and 7 (−80 to 77) and 95 (−66 to 277) for readmission (logistic, boosting). Two met the criterion for no useful gain, two were inconclusive. At weight 0.1, a planned secondary analysis, they were 67 to 167, with every interval above zero; 40 new training sets agreed. SMOTE and a Gaussian copula cost real patients in most settings. For untuned logistic models, tuning gained more than adding synthetic data. Records from a generator fitted to other real patients were worth 927 to 1,539.

**Conclusion.** Synthetic records did not dependably replace real patients at full weight. Used lightly, 2,500 of them were worth roughly 50 to 180 real patients. Both datasets are old and public, and no person has yet verified the analysis.

## Introduction

Many clinical prediction models are developed with too few patients [1]. Generating synthetic patients from the available ones is an attractive remedy, and it is often reported to help. In seven small health datasets, augmentation raised the area under the receiver operating characteristic curve (AUROC) by 4% to 43% in relative terms [2]. Gains have also been reported for readmission and for mortality in under-represented groups [3,4].

There is a reason for doubt. A generator fitted to 500 patients knows nothing that those 500 patients do not contain. Its records can still help, because adding noisy or model-based records acts as regularization [5], or as a prior distribution in the statistical sense [6]. But then the fair comparison is a model whose regularization has been tuned. For the related problem of class imbalance, oversampling has repeatedly failed to improve discrimination, and it distorts predicted risks [7,8]. One study found better AUROC but also poor calibration [9]. Recent theory for deep networks and for imbalanced data also finds that generated records can help or harm [10,11].

A second difficulty is scale. A gain of 0.01 in AUROC means little to someone deciding whether to recruit more patients. The natural question is: how many real patients would have done the same? This measure is not new. It has been used for image augmentation, as "effective extra samples" [12], and for language-model prompts [13]. We did not find it applied to synthetic patient records.

We therefore measured the real-patient equivalent of synthetic records in two clinical prediction tasks. The comparison was with tuned models, and controls showed whether the measure itself works.

## Materials and Methods

### Protocol

An internal protocol was written, dated and committed to version control before the main run. It is not a public registration. It was not blind: four small feasibility runs per dataset, using pool patients only, had already suggested little gain at full weight. An early timing run by mistake produced predictions for test patients. They were deleted without calculating any result. Analyses added later are marked *post hoc*.

### Data

The *intensive care* data came from the PhysioNet/Computing in Cardiology Challenge 2012 [14]: 34 predictors from the first 48 hours and in-hospital death (14.2%). Challenge sets a and b (8,000 patients) formed the pool, and set c (4,000; 585 deaths) the test set.

The *diabetes* data covered 130 US hospitals from 1999 to 2008 [15]. We kept the first encounter of each patient, so that no patient could appear twice, and removed 1,545 who died or were discharged to hospice, because readmission is impossible or has a different meaning for them. The outcome was readmission within 30 days (9.0%), with 22 predictors. A random 20,000 patients formed the test set (1,773 events) and 49,973 the pool.

### Design

One draw was one random order of the pool. Its first *n* patients were the real training set. The learning curve used *n* from 150 to 5,000 (14,000 for diabetes), and augmentation was studied at 200, 500, 1,000 and 2,000. There were 40 draws per dataset.

We compared:

- *Record generators:* sequential classification and regression trees, in the manner of synthpop [16], with the outcome generated first; and a Gaussian copula. Each added 5*n* records. Variants were *n* records, the outcome generated last, and a weight of 0.1 per synthetic record or a weight (0, 0.1 or 1) chosen by cross-validation.
- *Class balancing:* class weights, SMOTE [17] with categories decided by majority or copied from a parent record, and synthetic events only.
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

Because the lightly weighted records did better than we expected, we repeated that comparison in 40 new draws, against alternatives without synthetic data: the average of the two tuned models, and the tuning setting that was best on the test patients. A second program, written by the same AI system without the study's code, recalculated the primary results, refitted models with scikit-learn, and rebuilt the logistic comparisons with its own tree generator. **No person has verified the analysis.** Reporting follows the parts of TRIPOD+AI that apply [18].

## Results

### Does the scale work?

The learning curves rose at every step, so no smoothing was needed (Figure 1). Adding 500 real patients was measured as 616 (457 to 777) and 446 (346 to 611) patients for death, and 359 (248 to 508) and 417 (203 to 647) for readmission. Over all 16 combinations of dataset, learner and *n*, the interval included the true number in 14; the ratio of measured to true ranged from 0.65 to 1.29. The scale is therefore right in order of magnitude, but not to better than about a third.

The controls behaved as expected. Records from a generator fitted to other real patients were worth 927 to 1,539 patients at *n* = 500. Shuffled outcomes cost patients in all 16 combinations.

![**Figure 1. Learning curves and augmented models.** Mean AUROC over 40 draws; shading, 95% interval for the tuned curve. The vertical scales differ.](../07_Figures/figure1.png)

### Primary result

Adding 2,500 synthetic patients to 500 real ones changed AUROC by less than 0.01 in every case (Table 1). The upper limits exclude a gain of 100 patients for boosted models of death and logistic models of readmission. The other two results are inconclusive. Log loss gave a similar picture, except that boosted models of readmission gained 192 (44 to 389) patients. Over all four sizes, results at full weight were mixed: of 16 intervals for AUROC, 2 lay above zero and 2 below.

**Table 1. Real-patient equivalent of 2,500 synthetic patients added to 500 real ones**

| Outcome, learner | AUROC, 500 real | AUROC, plus 2,500 synthetic | Real-patient equivalent (95% CI) | 98.75% CI | Reading fixed in advance |
|---|---|---|---|---|---|
| ICU death, logistic | 0.823 | 0.826 | 56 (−47 to 177) | −75 to 191 | Inconclusive |
| ICU death, boosting | 0.817 | 0.813 | −66 (−153 to 34) | −177 to 63 | No useful gain |
| Diabetes readmission, logistic | 0.572 | 0.572 | 7 (−80 to 77) | −106 to 92 | No useful gain |
| Diabetes readmission, boosting | 0.550 | 0.555 | 95 (−66 to 277) | −138 to 350 | Inconclusive |

*CI, confidence interval; the 98.75% intervals allow for four primary results.*

### Lightly weighted synthetic records

With a weight of 0.1, so that 2,500 synthetic records count as 250, the equivalent at *n* = 500 was 67 to 167 patients, and all four intervals were above zero (Table 2, Figure 2). Over all sizes, 14 of 16 intervals were above zero, with a median of 27% of *n*. The changes in AUROC were small: +0.005 to +0.009 at *n* = 500. Choosing the weight by cross-validation gave 27 to 190 patients, less than the fixed weight in three of the four settings.

*Post hoc*, the gain appeared again in 40 new draws. It was not simple shrinkage: the same records with shuffled outcomes cost patients in three settings and had no clear effect in the fourth. For logistic regression the estimates were also higher than those for the best single penalty chosen on the test patients, clearly so for death; for readmission the intervals overlapped.

Synthetic data were not the only way to get there. Averaging the tuned logistic and boosted models, with no synthetic data, was worth far more to the boosted models (377 and 379 patients), and about the same to the logistic model of death. For the logistic model of readmission the average was worse. Adding lightly weighted records to both members of the average raised its AUROC by a further 0.004 (95% CI 0.001 to 0.007) for death and 0.005 (0.002 to 0.009) for readmission.

**Table 2. Real-patient equivalent (95% CI) of 2,500 synthetic records with weight 0.1, and of alternatives, at *n* = 500**

| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Planned arm, 40 main draws | 146 (93 to 211) | 140 (59 to 243) | 67 (41 to 109) | 167 (70 to 333) |
| Same, weight chosen by cross-validation | 82 (22 to 140) | 49 (−10 to 107) | 27 (1 to 61) | 190 (86 to 407) |
| ***Post hoc*, 40 new draws** | | | | |
| Weight 0.1 | 138 (80 to 231) | 101 (29 to 214) | 48 (16 to 96) | 181 (71 to 445) |
| Weight 0.1, synthetic outcomes shuffled | −90 (−168 to −29) | −103 (−163 to −58) | −50 (−98 to −13) | 28 (−85 to 138) |
| No synthetic data: penalty or tree setting best on test patients | 9 (−9 to 33) | 40 (6 to 93) | 24 (7 to 49) | 121 (42 to 288) |
| No synthetic data: average of the two real-only models | 108 (26 to 226) | 377 (239 to 589) | −140 (−229 to −60) | 379 (171 to 610) |

![**Figure 2. Real-patient equivalents of all methods at *n* = 500, tuned models.** Bars, 95% intervals. Dotted line, the correct value for 500 further real patients. Open circles and arrowheads mark values beyond the end of the learning curve.](../07_Figures/figure2.png)

### Other methods

The Gaussian copula was harmful, with intervals below zero in 14 of 16 combinations. SMOTE with majority categories was below zero in 15, and with parent categories in 12. Class weights never gave an interval above zero. Synthetic events alone did so 1 time in 16. The order of generation mattered: with the outcome generated last, the equivalent in the logistic model of death was −152 (−227 to −78).

Balancing also distorted risk (Table 3). Before the intercept shift, balanced models predicted a mean risk of 29% to 38% for death and 43% to 48% for readmission, against 14% and 9% observed. The shift corrected the mean. Precision at 80% sensitivity rose by more than about one percentage point only for death, and only when more real patients were used, directly or through the generator; the copula lowered it.

**Table 3. Performance of tuned logistic regression at *n* = 500**

| | AUROC | PPV at 80% sensitivity, % | Calibration slope, median | Mean predicted risk, % | After shift, % | Log loss after shift |
|---|---|---|---|---|---|---|
| **ICU death, logistic** | | | | | | |
| Real only | 0.823 | 31.0 | 1.07 | 14.1 | 14.1 | 0.330 |
| Trees, 2,500 | 0.826 | 31.7 | 1.06 | 14.2 | 14.2 | 0.327 |
| Trees, 2,500, weight 0.1 | 0.830 | 32.0 | 1.03 | 14.1 | 14.1 | 0.325 |
| Gaussian copula, 2,500 | 0.791 | 27.5 | 1.43 | 14.4 | 14.3 | 0.352 |
| Class weights | 0.823 | 31.1 | 1.07 | 36.9 | 14.2 | 0.328 |
| SMOTE, parent category | 0.819 | 30.5 | 0.98 | 36.3 | 14.2 | 0.331 |
| Trees, events only | 0.828 | 31.6 | 1.08 | 38.3 | 14.2 | 0.326 |
| Trees fitted to other patients | 0.844 | 34.0 | 1.03 | 14.1 | 14.1 | 0.314 |
| 500 further real patients | 0.839 | 33.4 | 1.03 | 14.1 | 14.2 | 0.318 |
| **Diabetes readmission, logistic** | | | | | | |
| Real only | 0.572 | 9.6 | 1.35 | 9.0 | 9.1 | 0.299 |
| Trees, 2,500 | 0.572 | 9.6 | 1.52 | 9.1 | 9.1 | 0.299 |
| Trees, 2,500, weight 0.1 | 0.577 | 9.7 | 1.38 | 9.1 | 9.1 | 0.298 |
| Gaussian copula, 2,500 | 0.560 | 9.5 | 1.23 | 9.1 | 9.2 | 0.300 |
| Class weights | 0.560 | 9.5 | 1.75 | 47.8 | 9.1 | 0.300 |
| SMOTE, parent category | 0.550 | 9.4 | 1.40 | 47.9 | 9.1 | 0.300 |
| Trees, events only | 0.567 | 9.6 | 1.61 | 48.4 | 9.2 | 0.299 |
| Trees fitted to other patients | 0.611 | 10.2 | 1.20 | 9.1 | 9.2 | 0.295 |
| 500 further real patients | 0.592 | 10.0 | 1.54 | 8.9 | 9.1 | 0.297 |

*PPV, positive predictive value (precision). Means over 40 draws unless stated. "After shift" uses the intercept shift estimated by cross-validation. Results for boosting are in the supplement.*

### Tuning compared with synthetic data

For default logistic regression, synthetic data looked useful: at *n* = 500 the gain was worth 142 and 128 patients on the learning curve of default models. Tuning the penalty, with no synthetic data, was worth 174 and 373 (Figure 3). For default boosting, synthetic data at full weight did not help at *n* = 500, whereas tuning did.

![**Figure 3. Synthetic data and tuning.** Change in AUROC from adding 5*n* tree-generated records or from tuning. Filled symbols are compared with default real-only models, open symbols with tuned real-only models. Bars, 95% intervals; the vertical scales differ.](../07_Figures/figure3.png)

### Choosing the best method on the test set

If we had tried seven synthetic methods and, in each draw, reported the one with the best test AUROC, the apparent gain in boosted models of readmission would have been 0.021 at *n* = 500, positive in 90% of draws. Choosing by cross-validation among the same methods and the real-only model gave −0.000 (95% CI −0.006 to 0.005). For logistic models of readmission, choice on the test set gave +0.009 and choice by cross-validation −0.014.

### Checks

The second program reproduced the four primary estimates, and its interval limits, from an exact AUROC bootstrap with 200 replicates, differed by at most 20 patients. Sixty logistic models refitted with scikit-learn had the same AUROC to five decimals. With its own generator and folds, it found equivalents of 31 (death) and −32 (readmission) for logistic regression at full weight, and 167 and 43 at weight 0.1. All 27 constructed cases passed.

## Discussion

Five synthetic patients for every real one did not dependably replace any real patients. When the same records were given one tenth of the weight of a real patient, they did have value: something like 50 to 180 real patients for 500 real and 2,500 synthetic. One real patient was then worth roughly 14 to 50 synthetic ones. A generator that had seen other real patients did far better, which shows where the value comes from.

Our expectation was that any gain would vanish once regularization was tuned. That was largely true at full weight and not true at low weight. This does not mean that synthetic records contain new information. They carry the assumptions of the generator, here that each variable depends on a few others through splits, and they pull the prediction model toward them. This is how a prior distribution works, and synthetic records have been proposed for exactly that purpose [6]. Weighting is known to matter when real and surrogate data are combined, and even unrelated data can reduce error through shrinkage [19]. The copula shows the other side: a generator with unsuitable assumptions does harm.

The gain should be kept in proportion. The largest change in AUROC at low weight was about 0.01 at *n* = 500. A plain average of two models did better in the boosted models. Whoever has 500 patients should first tune the model, then consider averaging, and only then lightly weighted synthetic records. Class balancing gave nothing in discrimination and distorted the risks, in line with earlier work [7,8].

Our results differ from the more favorable reports partly because of the comparison. In one study's applications to seven small datasets, the reported amount of synthetic data was the one with the highest AUROC over the outer test folds [2]. In another, it was chosen on 10,000 real validation patients, many more than were available for training [20]. In our data, choosing among seven methods on the test set created apparent gains that honest selection did not deliver. The second of those studies also found that sampling with replacement did as well as synthetic data for one type of model. A benchmark outside medicine likewise found little evidence of benefit [21].

The real-patient scale has practical use. It can be compared directly with the cost of recruitment, and it has a built-in test: add real patients and see whether they are counted correctly. That test showed errors of up to about a third here, a warning against reading any such number too precisely.

### Limitations

We studied two public datasets, one with weak predictors, and both 15 or more years old. Generators were limited to trees and a copula; neural and pretrained generators may do better, although a pretrained one brings in outside information, as our positive control did. The weight of 0.1 was a single value fixed in advance, not an optimum. The predictors were few (36 and 54 columns after coding), and results may differ in high-dimensional data.

New draws are not a new population: they shared the test patients and the pool with the main run. The lightly weighted arm was planned as a secondary analysis, and it became prominent because it succeeded. It needs confirmation in other datasets. Two of the four primary results were inconclusive. Tuned penalties are themselves unstable in small samples [22,23], which limits every method here, including the reference. Intervals in intensive care are probably too narrow at large *n*, because the draws overlap. The same AI system wrote both programs.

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

1. Riley RD, Snell KI, Ensor J, Burke DL, Harrell Jr FE, Moons KG, et al. Minimum sample size for developing a multivariable prediction model: PART II ‐ binary and time‐to‐event outcomes. Statistics in Medicine. 2018;38:1276-1296. https://doi.org/10.1002/sim.7992

2. Liu D, Kababji SE, Mitsakakis N, Pilgram L, Walters TD, Clemons M, et al. Augmenting small tabular health data for training prognostic ensemble machine learning models using generative models. BMC Medical Informatics and Decision Making. 2025;25:435. https://doi.org/10.1186/s12911-025-03266-3

3. Brothers T, Adhikari K, Ramazani M, Imtiaz A, Al-Mamun M. Synthetic data-augmented machine learning for 30-day readmission prediction in patients with chronic conditions: a retrospective real-world study. BMJ Open. 2026;16:e108273. https://doi.org/10.1136/bmjopen-2025-108273

4. Perets O, Rappoport N. Subpopulation-specific synthetic electronic health records can increase mortality prediction performance. JAMIA Open. 2025;8:ooaf091. https://doi.org/10.1093/jamiaopen/ooaf091

5. Bishop CM. Training with Noise is Equivalent to Tikhonov Regularization. Neural Computation. 1995;7:108-116. https://doi.org/10.1162/neco.1995.7.1.108

6. Huang D, Stein N, Rubin DB, Kou SC. Catalytic prior distributions with application to generalized linear models. Proceedings of the National Academy of Sciences. 2020;117:12004-12010. https://doi.org/10.1073/pnas.1920913117

7. van den Goorbergh R, van Smeden M, Timmerman D, Van Calster B. The harm of class imbalance corrections for risk prediction models: illustration and simulation using logistic regression. Journal of the American Medical Informatics Association. 2022;29:1525-1534. https://doi.org/10.1093/jamia/ocac093

8. Andersen AK, Mehdizavareh H, Khan A, Becher T, Britsch S, Britsch M, et al. Tipping the Balance: Impact of Class Imbalance Correction on the Performance of Clinical Risk Prediction Models. arXiv. 2026. arXiv:2603.00208

9. Welvaars K, Oosterhoff JHF, van den Bekerom MPJ, Doornberg JN, van Haarst EP, van der Zee JA, et al. Implications of resampling data to address the class imbalance problem (IRCIP): an evaluation of impact on performance between classification algorithms in medical data. JAMIA Open. 2023;6:ooad033. https://doi.org/10.1093/jamiaopen/ooad033

10. Kua D, Song Y. Generative Data Augmentation Without External Data: An Empirical and Theoretical Study on Deep Networks. arXiv. 2026. arXiv:2611.21467

11. Ma Z, Zhang AR. Synthetic Augmentation in Imbalanced Learning: When It Helps, When It Hurts, and How Much to Add. arXiv. 2026. arXiv:2601.16120

12. Geiping J, Goldblum M, Somepalli G, Shwartz-Ziv R, Goldstein T, Wilson AG. How Much Data Are Augmentations Worth? An Investigation into Scaling Laws, Invariance, and Implicit Regularization. arXiv. 2022. arXiv:2210.06441

13. Scao TL, Rush AM. How Many Data Points is a Prompt Worth? arXiv. 2021. arXiv:2103.08493

14. Goldberger AL, Amaral LAN, Glass L, Hausdorff JM, Ivanov PC, Mark RG, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation. 2000;101. https://doi.org/10.1161/01.cir.101.23.e215

15. Strack B, DeShazo JP, Gennings C, Olmo JL, Ventura S, Cios KJ, et al. Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records. BioMed Research International. 2014;2014:1-11. https://doi.org/10.1155/2014/781670

16. Nowok B, Raab GM, Dibben C. synthpop  : Bespoke Creation of Synthetic Data in  R. Journal of Statistical Software. 2016;74. https://doi.org/10.18637/jss.v074.i11

17. Chawla NV, Bowyer KW, Hall LO, Kegelmeyer WP. SMOTE: Synthetic Minority Over-sampling Technique. Journal of Artificial Intelligence Research. 2002;16:321-357. https://doi.org/10.1613/jair.953

18. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378. https://doi.org/10.1136/bmj-2023-078378

19. Jain A, Montanari A, Sasoglu E. Scaling laws for learning with real and surrogate data. arXiv. 2024. arXiv:2402.04376

20. Huet-Dastarac M, Dankar FK, Liu D, El Kababji S, Pilgram L, El Emam K. An Evaluation of Pretrained Generative Models for Augmenting Small Health Data: Comparative Modeling Study. Journal of Medical Internet Research. 2026;28:e88678-e88678. https://doi.org/10.2196/88678

21. Manousakas D, Aydöre S. On the Usefulness of Synthetic Tabular Data Generation. arXiv. 2023. arXiv:2306.15636

22. Šinkovec H, Heinze G, Blagus R, Geroldinger A. To tune or not to tune, a case study of ridge logistic regression in small or sparse datasets. BMC Medical Research Methodology. 2021;21:199. https://doi.org/10.1186/s12874-021-01374-y

23. Riley RD, Snell KI, Martin GP, Whittle R, Archer L, Sperrin M, et al. Penalization and shrinkage methods produced unreliable clinical prediction models especially when sample size was small. Journal of Clinical Epidemiology. 2021;132:88-96. https://doi.org/10.1016/j.jclinepi.2020.12.005
