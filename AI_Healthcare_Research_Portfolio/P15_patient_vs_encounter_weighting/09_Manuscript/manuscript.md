---
title: "Equal patient weighting in training did not find more readmitted patients under a fixed flagging budget; limiting repeat flags did, at a cost"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Who gets the flags? Training weights, repeat flags and the unit of evaluation in readmission prediction. (2) Frequent admissions and readmission models: a comparison of training weights and flagging policies.

**Keywords:** patient readmission; clinical prediction rules; informative cluster size; diabetes mellitus; resource allocation

## Abstract

**Objective.** Patients admitted often supply many rows when a readmission model is trained. We tested whether weighting patients equally finds more distinct readmitted patients when only a fixed number of discharges can be flagged.

**Methods.** Retrospective study of 84,545 hospital encounters of 59,492 patients (Diabetes 130-US hospitals, 1999 to 2008). Logistic regression was trained with encounter, equal-patient and other weights in repeated cross-validation split by patient, and 10% of encounters were flagged. The primary outcome was the proportion of patients with a 30-day readmission who were flagged at an encounter followed by one. We also compared unlimited flags with one flag per patient.

**Results.** Encounter weighting found 20.4% of readmitted patients and equal weighting 20.3% (difference −0.1 percentage points, 95% CI −0.4 to 0.2), equivalent within the preset margin of 1 point. Equal weighting under-predicted the number of readmissions (observed/expected 1.31). Allowing one flag per patient found 2.6 points more patients (1.9 to 3.3) but fewer flags were followed by readmission (20.5% against 26.0%), and fewer patients with five or more encounters were found (33.6% against 50.1%). This gain vanished when encounter order was shuffled.

**Conclusion.** In these data, how flags may repeat mattered more than how patients were weighted in training. The gain depends on encounter order, which could be inferred but not verified. No benefit to patients was studied.

## Introduction

Hospitals use models to choose which discharged patients receive extra follow-up. Capacity is limited, so only some discharges can be flagged. The models are usually trained on encounters, and a patient admitted ten times supplies ten rows while a patient admitted once supplies one. If frequently admitted patients differ from others, such a model may be fitted mainly to them, and the flags may go to the same few people again and again.

Statisticians call this informative cluster size: the number of observations per person is related to the outcome. Two standard remedies are to analyse one randomly chosen observation per person many times and average the results [1], or to weight each observation by the inverse of the person's number of observations [2]. They answer a question about the typical patient and not about the typical encounter [3].

Some of this has been tested in prediction. For suicide risk after mental health visits, training on one resampled visit per person did not improve performance [4]. For readmission in diabetes, models using only first discharges gave misleading Brier scores, and a model weighted by inverse cluster size gave more conservative performance estimates [5]. A model built on one admission per patient lost accuracy when applied to all admissions, most of all in heavy users [6]. In multicentre data, ignoring informative cluster size harmed the calibration of average predictions [7].

These studies scored encounters or visits. They did not ask how many different patients are found when the number of flags is fixed. That number depends on three choices that are easily confused: how patients are weighted in *training*, whether the *flagging policy* lets a patient be flagged repeatedly, and whether *evaluation* counts encounters or patients. The last is known to matter for models that predict repeatedly: a sepsis model had an AUROC of 0.86 per patient and 0.62 per prediction [8], and early warning scores are now reported at both levels [9].

We asked whether equal patient weighting in training finds more distinct readmitted patients than encounter weighting under a fixed budget, and how its effect compares with that of the flagging policy and of the unit of evaluation.

## Methods

### Data

We used the public Diabetes 130-US hospitals dataset [10]: 101,766 inpatient encounters of 71,518 patients with diabetes from 1999 to 2008. Stays lasted 1 to 14 days and included laboratory tests and medication. The outcome was readmission within 30 days as recorded in the dataset. An encounter followed by such a readmission is called *positive*, and a patient with at least one positive encounter a *readmitted patient*.

We excluded 2,423 encounters that ended in death or discharge to hospice, because the dead cannot be readmitted and flagging to prevent readmission does not fit hospice care. A sensitivity analysis kept them. A random 15% of the remaining patients (10,498) was used to choose settings and test code, and was then discarded.

The dataset has no dates. We used the order of encounter identifiers as the order in time, and checked it. Among consecutive encounters of the same patient the age group rose 1,567 times and fell 18 times, and a label of "no readmission" was given to only 1.6% of encounters that were followed by another one. However, 13 of 1,652 encounters ending in death were not the patient's last. The order is therefore plausible for nearly all patients but is not proven.

### Models and training weights

The main model was logistic regression with a slight ridge penalty on 102 predictors: demographics, admission and discharge type, length of stay, numbers of tests and drugs, diagnosis groups, diabetes tests and drugs, and the numbers of inpatient, emergency and outpatient visits in the year before the encounter. These prior-year counts are known at the time and are legitimate predictors. The total number of a patient's encounters in the dataset includes the future and was never a predictor. Gradient boosting (LightGBM) was the second model.

We compared these ways of training:

- *encounter*: every encounter has the same weight (reference);
- *equal*: each encounter is weighted 1/n, where n is the patient's number of encounters in the training data;
- *capped*: each patient counts as at most two encounters;
- *one random encounter* per patient, and, for logistic regression, the average of 20 such models;
- *random intercept*: a logistic model with a normally distributed patient effect, averaged over that distribution for new patients;
- *first encounter only*;
- *readmitted patients count once* (exploratory): each positive encounter is weighted by the inverse of the patient's number of positive encounters, and other encounters keep full weight.

### Flagging policies and outcomes

Every comparison used the same number of flags: 10% of the test encounters. In the primary policy the highest-scoring encounters were flagged, so a patient could be flagged repeatedly. In the *one-flag* policy a patient was flagged only at the first encounter whose score reached the threshold, and the threshold was lowered until the same number of flags was spent. Thresholds were set on the test data so that every approach used exactly the same budget.

The primary outcome was the proportion of readmitted patients flagged at a positive encounter. The primary contrast was equal minus encounter weighting, with logistic regression and repeated flags. We set beforehand a margin of 1 percentage point, about one more patient found per 100 who are readmitted, below which we regarded a difference as unimportant.

Secondary outcomes were the proportion of positive encounters flagged, the proportion of flags followed by readmission, the share of flags that went to a patient already flagged, and results by number of encounters. AUROC and calibration (observed divided by expected readmissions) were computed twice, with each encounter counted equally and with each patient counted equally.

### Analysis

Patients were divided at random into five parts; each part was scored by a model trained on the other four. This was repeated 10 times with new divisions, and results were averaged. Confidence intervals are percentiles of 1,000 bootstrap samples of patients, with thresholds recomputed each time and the fitted models held fixed. Because this leaves out the variation from refitting, a post hoc bootstrap also refitted the models. Secondary results are not corrected for multiple comparisons.

In a negative control, patient identities were shuffled across encounters, which keeps the number of encounters per patient but breaks every link between them, and all steps were repeated. In a simulation with known truth, the number of encounters was unrelated to risk (S0); a hidden risk raised both (S1); or, in addition, predictors acted differently in frequent attenders, who were either 7% of patients supplying 58% of encounters (S2) or 20% of patients making up about half of the readmitted (S3). S2 was designed by trial to find a case in which equal weighting helps. Each scenario was run 100 times.

The protocol was written and committed to version control before any evaluation patient was scored. It was not publicly registered. It lists what had been seen beforehand, including results in the discarded 15%. Reporting follows TRIPOD+AI where it applies [11]. Analyses added later are marked post hoc.

## Results

### Patients

The evaluation included 84,545 encounters of 59,492 patients, of whom 7,515 were readmitted patients (Table 1). Those with several encounters were 23.5% of patients and supplied 46.2% of encounters. The readmission rate rose from 4.3% in patients with one encounter to 28.6% in those with five or more. It was 11.4% per encounter but 7.4% when each patient counted equally. Part of this link is built in, because a readmission often appears in the data as a further encounter.

**Table 1. Patients and encounters by number of encounters per patient.**

| Encounters per patient | Patients | Encounters | Readmitted patients | Encounters followed by readmission, % |
|---|---|---|---|---|
| 1 | 45,505 | 45,505 | 1,947 | 4.3 |
| 2 | 8,802 | 17,604 | 2,534 | 15.2 |
| 3 to 4 | 3,877 | 12,758 | 1,974 | 20.0 |
| 5 or more | 1,308 | 8,678 | 1,060 | 28.6 |
| All | 59,492 | 84,545 | 7,515 | 11.4 |

### Weights in training

Encounter weighting found 20.4% of readmitted patients (95% CI 19.6 to 21.1) and equal weighting 20.3% (19.5 to 21.0). The difference was −0.1 percentage points (−0.4 to 0.2), inside the 1-point margin on both sides. Over the 10 divisions it ranged from −0.3 to 0.0. When the models were also refitted in each bootstrap sample, the interval was wider (−0.7 to 0.5) but still inside the margin. Gradient boosting gave −0.1 points (−0.4 to 0.3).

No planned alternative moved the result by as much as 1 point (Figure 1a, Table 2). Capping at two encounters added 0.5 points (0.3 to 0.8). The random-intercept model, whose estimated patient standard deviation was 0.41, added 0.2. The exploratory weighting that counted each readmitted patient once added 1.3 points (0.7 to 1.9), mostly by spreading flags over more patients, and lowered AUROC per encounter from 0.662 to 0.650. With one flag per patient it added nothing (0.1; −0.4 to 0.7).

![**Figure 1. Effect of training weights on the proportion of readmitted patients found.** Each point is the difference from encounter weighting with the same number of flags; bars are 95% confidence intervals with models held fixed. The grey band is the preset margin of 1 percentage point. *Exploratory.](../07_Figures/figure1.png)

**Table 2. Training weights and flagging policies, logistic regression, flags for 10% of encounters.** O/E: observed divided by expected readmissions. Intervals for patients found are in the text and supplement; none were computed for the other columns.

| Training | Patients found, repeated flags, % | Patients found, one flag, % | Flags to a patient already flagged, % | AUROC per encounter | AUROC per patient | O/E per encounter | O/E per patient |
|---|---|---|---|---|---|---|---|
| Encounter | 20.4 | 23.0 | 37.5 | 0.662 | 0.675 | 1.00 | 0.74 |
| Equal | 20.3 | 22.9 | 36.0 | 0.661 | 0.680 | 1.31 | 1.00 |
| Capped at 2 | 20.9 | 23.1 | 35.0 | 0.661 | 0.677 | 1.13 | 0.83 |
| One random encounter | 20.2 | 22.7 | 36.0 | 0.659 | 0.678 | 1.31 | 1.00 |
| Average of 20 such models | 20.3 | 22.9 | 36.0 | 0.661 | 0.680 | 1.31 | 1.00 |
| Random intercept | 20.6 | 23.2 | 35.9 | 0.662 | 0.676 | 1.02 | 0.75 |
| First encounter only | 20.4 | 23.2 | 35.0 | 0.661 | 0.677 | 1.01 | 0.76 |
| Readmitted patients once* | 21.7 | 23.1 | 23.2 | 0.650 | 0.671 | 1.24 | 0.86 |

*Exploratory.

### Who received the flags

Flags were concentrated whichever weights were used. Patients with three or more encounters supplied 25% of encounters but received 64% of flags with encounter weights and 62% with equal weights. Among readmitted patients, 50.1% of those with five or more encounters were found, against 16.3% of those with one (Figure 2a). Equal weighting narrowed this gap only a little: the proportion found changed by 1.1 points in patients with one encounter (0.5 to 1.9) and by −1.8 points in those with five or more (−2.8 to −0.8).

Prior-year counts explained much of the concentration. Without them, 34% of flags went to patients with three or more encounters, and AUROC per encounter fell from 0.662 to 0.616. Yet with repeated flags these predictors did not clearly raise the number of distinct patients found (0.3 points, −0.5 to 0.9; post hoc). With one flag per patient they added 2.1 points (1.4 to 2.9). Without the counts, equal minus encounter weighting was 0.46 points (−0.04 to 0.88), so the interval came close to the upper margin.

### Flagging policy

With encounter weights, allowing at most one flag per patient found 23.0% of readmitted patients instead of 20.4%, a gain of 2.6 points (1.9 to 3.3), or about 197 more patients for 8,454 flags. Gradient boosting gave 3.5 points (2.8 to 4.1). Equal weighting added nothing under this policy either (−0.1; −0.5 to 0.3) and with boosting was slightly worse (−0.5; −0.9 to −0.2).

The gain had a price. Fewer flags were followed by readmission (20.5% against 26.0%), and fewer positive encounters were caught (17.9% against 22.7%). The proportion found fell from 50.1% to 33.6% in patients with five or more encounters and rose in all others (Figure 2a). Repeat flags were often right: 30.3% of them were followed by readmission, against 23.4% of first flags and 17.3% of the flags that the one-flag policy used instead (post hoc). They mostly identified people already found. A limit of two flags lay between, finding 22.7% of patients with 22.4% of flags followed by readmission (Figure 2b; post hoc).

The gain also depended on the prior-year counts: without them it was 0.8 points (0.4 to 1.1). Above all, it rested on the order of encounters. When the order within each patient was shuffled, it disappeared (−0.4 points, −1.0 to 0.2). A one-flag policy works here because it flags at an early encounter, and early encounters are more often followed by another.

![**Figure 2. Who is found, and the price of limiting repeat flags.** Logistic regression, flags for 10% of encounters. (a) Bars are 95% confidence intervals; numbers of readmitted patients in brackets. (b) Post hoc: each point uses the same number of flags with a different limit per patient; the axes do not start at zero.](../07_Figures/figure2.png)

### Unit of evaluation

The same model looked different by unit. With encounter weights, 22.7% of positive encounters but 20.4% of readmitted patients were found. AUROC was 0.662 per encounter and 0.675 per patient. Each way of training was calibrated on average only in its own unit. The encounter-weighted model predicted the right number of readmissions per encounter (O/E 1.00) but too many when patients counted equally (0.74); equal weighting was the reverse (1.31 and 1.00). The ranking of the two approaches by AUROC also changed with the unit, though the differences were at most a few thousandths.

### Controls and sensitivity analyses

With shuffled identities, equal minus encounter weighting was −0.05 points (−0.18 to 0.09) and the one-flag gain also vanished (−0.1; −0.3 to 0.1). In simulation, equal weighting changed nothing when patients shared the same predictor effects (S0, S1), even when frequent attenders were at higher risk (Figure 3). When effects differed, it found 3.8 points more patients in S2, but only with one flag per patient; with repeated flags it found fewer (−1.0), and in S3 it was worse under both policies.

Results were similar at budgets of 5% and 20%: equal minus encounter weighting was 0.1 (−0.2 to 0.3) and 0.2 (−0.1 to 0.6) points, and the one-flag gain 2.7 and 2.5. Keeping encounters that ended in death or hospice made no difference (0.1; −0.3 to 0.3). Ranking by prior-year admissions alone found 16.3% of patients, 4.1 points fewer than the model (post hoc).

![**Figure 3. Simulated data with known truth.** Mean difference over 100 runs with 95% intervals for the mean. Equal weighting helps only when predictors act differently in a small group that supplies most encounters, and only with one flag per patient.](../07_Figures/figure3.png)

## Discussion

Weighting patients equally in training did not find more readmitted patients. The difference was close to zero, and an interval that allows for refitting stayed within 1 percentage point. This agrees with the earlier finding that resampling one visit per person did not help suicide prediction [4], and extends it to an outcome that counts patients and to a fixed number of flags.

The training data did favour frequently admitted patients, in the sense that they supplied more rows per person and received most of the flags. But weighting could not undo this, for two reasons. First, weights change the ranking mainly when the predictors act differently in frequent attenders and in others and the model cannot represent this. Our simulation shows that higher risk in frequent attenders is not enough. Second, these patients really were at higher risk, and prior admissions, which any good model uses, say so. Even where we built data to favour equal weighting, it helped only when repeat flags were also limited, and in another setting it did harm.

Equal weighting has a further drawback. A readmission usually creates another encounter, so weighting by the inverse of the number of encounters gives less weight to encounters that were followed by readmission. The resulting model predicts risk for a typical patient's typical encounter and here understated the number of readmissions per encounter by about a quarter. A hospital that reads these numbers as the risk after this discharge would be misled. This is not an error of the method, which answers a different question [2,3]. It means the unit must be chosen on purpose and stated.

The flagging policy had a larger effect. If the aim is to reach as many different people as possible once, limiting repeat flags serves it better than changing the training. If the aim is to act before as many readmissions as possible, repeat flags are the better use of the budget, since they were the flags most often followed by readmission. A single limit therefore moves resources from the most often admitted patients to others. Whether that is desirable depends on whether a first contact helps more than a further one, which these data cannot show. The post hoc finding that prior-year counts improved AUROC but not the number of distinct patients found with repeated flags points the same way: a better score per encounter need not mean more people reached. A recent study of the same dataset also examined prioritisation of 10% of patients, but built its cohort from each patient's first encounter, where the question of repeat flags does not arise [12].

This study has limitations. The most important concerns time. The dataset has no dates, and the gain from one flag per patient disappeared when encounter order was ignored. The order of identifiers fits the other evidence but is undocumented, and dated records are needed to confirm the result. In practice a limit would apply for a period, such as 90 days, and not for ever; we could not test this. The last recorded encounter of a patient is rarely followed by a recorded readmission, partly because the record ends there, which may favour policies that flag early. The data are from US hospitals before 2009, only patients with diabetes and stays of 1 to 14 days are included, and readmissions that did not meet the inclusion rules may appear only as a label. Hospitals are not identified. Discrimination was modest. Flag thresholds were set on the test data to equalise the budget, so a real system would miss its budget by some amount. The main intervals hold the models fixed, and the refitted interval rests on 60 samples. We made many secondary comparisons without correction. Finally, no intervention was studied.

In conclusion, developers who worry that frequent attenders dominate a readmission model should not expect equal patient weighting to spread the flags. They should decide whether the aim is to reach patients or to anticipate readmissions, set the rule for repeat flags accordingly, and report results in that unit.

## Data availability

The data are public: Diabetes 130-US hospitals for years 1999-2008, UCI Machine Learning Repository (https://archive.ics.uci.edu/dataset/296), CC BY 4.0. No raw data are redistributed.

## Code availability

Code, protocol and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study used only public, de-identified data. [AUTHOR TO CONFIRM institutional determination]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. The same system wrote a separate program that recomputed the main results. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

1. Hoffman EB, Sen PK, Weinberg CR. Within-cluster resampling. Biometrika. 2001;88:1121-1134. https://doi.org/10.1093/biomet/88.4.1121

2. Williamson JM, Datta S, Satten GA. Marginal Analyses of Clustered Data When Cluster Size Is Informative. Biometrics. 2003;59:36-42. https://doi.org/10.1111/1541-0420.00005

3. Seaman S, Pavlou M, Copas A. Review of methods for handling confounding by cluster and informative cluster size in clustered data. Statistics in Medicine. 2014;33:5371-5387. https://doi.org/10.1002/sim.6277

4. Coley RY, Walker RL, Cruz M, Simon GE, Shortreed SM. Clinical risk prediction models and informative cluster size: Assessing the performance of a suicide risk prediction algorithm. Biometrical Journal. 2021;63:1375-1388. https://doi.org/10.1002/bimj.202000199

5. Zhao H, Tanner S, Golden SH, Fisher SG, Rubin DJ. Common sampling and modeling approaches to analyzing readmission risk that ignore clustering produce misleading results. BMC Medical Research Methodology. 2020;20:281. https://doi.org/10.1186/s12874-020-01162-0

6. van Walraven C, Wong J, Forster AJ, Hawken S. Predicting post‐discharge death or readmission: deterioration of model performance in population having multiple admissions per patient. Journal of Evaluation in Clinical Practice. 2012;19:1012-1018. https://doi.org/10.1111/jep.12012

7. Pavlou M, Ambler G, Omar RZ. Risk prediction in multicentre studies when there is confounding by cluster or informative cluster size. BMC Medical Research Methodology. 2021;21:135. https://doi.org/10.1186/s12874-021-01321-x

8. Tuttle M, Maas CCHM, An J, Wessler BS, Harvey WF, Selker HP, et al. Patient Versus Prediction-Level Evaluation of a Dynamic Clinical Prediction Model of Sepsis. Preprint. 2026. https://doi.org/10.64898/2026.05.26.26354141

9. Edelson DP, Churpek MM, Carey KA, Lin Z, Huang C, Siner JM, et al. Early Warning Scores With and Without Artificial Intelligence. JAMA Network Open. 2024;7:e2438986. https://doi.org/10.1001/jamanetworkopen.2024.38986

10. Strack B, DeShazo JP, Gennings C, Olmo JL, Ventura S, Cios KJ, et al. Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records. BioMed Research International. 2014;2014:1-11. https://doi.org/10.1155/2014/781670

11. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ. 2024;385:e078378. https://doi.org/10.1136/bmj-2023-078378

12. Minayi E, Aydoğan Y. How Information Timing Shapes Capacity-Constrained Prioritization of 30-Day Readmission Risk in Diabetic Inpatients. Acta Infologica. 2026;10:1062-1090. https://doi.org/10.26650/acin.2076569
