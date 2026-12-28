---
title: "Equal patient weighting in training did not find more readmitted patients under a fixed flagging budget; limiting repeat flags did, at a cost"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Who gets the flags? Training weights, repeat flags and the unit of evaluation in readmission prediction. (2) Frequent admissions and readmission models: a comparison of training weights and flagging policies.

**Keywords:** patient readmission; clinical prediction rules; informative cluster size; diabetes mellitus; resource allocation

## Abstract

**Objective.** Patients admitted often supply many rows when a readmission model is trained. We tested whether weighting patients equally finds more distinct readmitted patients when only a fixed number of discharges can be flagged.

**Methods.** Retrospective study of {{cohort:encounters|i}} hospital encounters of {{cohort:patients|i}} patients (Diabetes 130-US hospitals, 1999 to 2008). Logistic regression was trained with encounter, equal-patient and other weights in repeated cross-validation split by patient, and 10% of encounters were flagged. The primary outcome was the proportion of patients with a 30-day readmission who were flagged at an encounter followed by one. We also compared unlimited flags with one flag per patient.

**Results.** Encounter weighting found {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}}% of readmitted patients and equal weighting {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/est|p1}}% (difference {{primary:primary/est|p1}} percentage points, 95% CI {{primary:primary/ci|p1}}), equivalent within the preset margin of 1 point. Equal weighting under-predicted the number of readmissions (observed/expected {{models:config=main&learner=logit&arm=equal/oe_enc|f2}}). Allowing one flag per patient found {{primary:policy/est|p1}} points more patients ({{primary:policy/ci|p1}}) but fewer flags were followed by readmission ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=ppv/est|p1}}% against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=ppv/est|p1}}%), and fewer patients with five or more encounters were found ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n5plus/est|p1}}% against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/est|p1}}%). This gain vanished when encounter order was shuffled.

**Conclusion.** In these data, how flags may repeat mattered more than how patients were weighted in training. The gain depends on encounter order, which could be inferred but not verified. No benefit to patients was studied.

## Introduction

Hospitals use models to choose which discharged patients receive extra follow-up. Capacity is limited, so only some discharges can be flagged. The models are usually trained on encounters, and a patient admitted ten times supplies ten rows while a patient admitted once supplies one. If frequently admitted patients differ from others, such a model may be fitted mainly to them, and the flags may go to the same few people again and again.

Statisticians call this informative cluster size: the number of observations per person is related to the outcome. Two standard remedies are to analyse one randomly chosen observation per person many times and average the results [@hoffman], or to weight each observation by the inverse of the person's number of observations [@williamson]. They answer a question about the typical patient and not about the typical encounter [@seaman].

Some of this has been tested in prediction. For suicide risk after mental health visits, training on one resampled visit per person did not improve performance [@coley]. For readmission in diabetes, models using only first discharges gave misleading Brier scores, and a model weighted by inverse cluster size gave more conservative performance estimates [@zhao]. A model built on one admission per patient lost accuracy when applied to all admissions, most of all in heavy users [@walraven]. In multicentre data, ignoring informative cluster size harmed the calibration of average predictions [@pavlou].

These studies scored encounters or visits. They did not ask how many different patients are found when the number of flags is fixed. That number depends on three choices that are easily confused: how patients are weighted in *training*, whether the *flagging policy* lets a patient be flagged repeatedly, and whether *evaluation* counts encounters or patients. The last is known to matter for models that predict repeatedly: a sepsis model had an AUROC of 0.86 per patient and 0.62 per prediction [@tuttle], and early warning scores are now reported at both levels [@edelson].

We asked whether equal patient weighting in training finds more distinct readmitted patients than encounter weighting under a fixed budget, and how its effect compares with that of the flagging policy and of the unit of evaluation.

## Methods

### Data

We used the public Diabetes 130-US hospitals dataset [@strack]: {{cohort:all_encounters|i}} inpatient encounters of {{cohort:all_patients|i}} patients with diabetes from 1999 to 2008. Stays lasted 1 to 14 days and included laboratory tests and medication. The outcome was readmission within 30 days as recorded in the dataset. An encounter followed by such a readmission is called *positive*, and a patient with at least one positive encounter a *readmitted patient*.

We excluded {{cohort:excluded_encounters|i}} encounters that ended in death or discharge to hospice, because the dead cannot be readmitted and flagging to prevent readmission does not fit hospice care. A sensitivity analysis kept them. A random 15% of the remaining patients ({{cohort:dev_patients|i}}) was used to choose settings and test code, and was then discarded.

The dataset has no dates. We used the order of encounter identifiers as the order in time, and checked it. Among consecutive encounters of the same patient the age group rose {{cohort:order/age_rises|i}} times and fell {{cohort:order/age_falls|i}} times, and a label of "no readmission" was given to only {{cohort:order/no_label_nonlast|p1}}% of encounters that were followed by another one. However, {{cohort:order/death_not_last|i}} of {{cohort:order/deaths|i}} encounters ending in death were not the patient's last. The order is therefore plausible for nearly all patients but is not proven.

### Models and training weights

The main model was logistic regression with a slight ridge penalty on {{cohort:predictors|i}} predictors: demographics, admission and discharge type, length of stay, numbers of tests and drugs, diagnosis groups, diabetes tests and drugs, and the numbers of inpatient, emergency and outpatient visits in the year before the encounter. These prior-year counts are known at the time and are legitimate predictors. The total number of a patient's encounters in the dataset includes the future and was never a predictor. Gradient boosting (LightGBM) was the second model.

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

In a negative control, patient identities were shuffled across encounters, which keeps the number of encounters per patient but breaks every link between them, and all steps were repeated. In a simulation with known truth, the number of encounters was unrelated to risk (S0); a hidden risk raised both (S1); or, in addition, predictors acted differently in frequent attenders, who were either 7% of patients supplying {{extra:simulated/S2/frequent_share_encounters|p0}}% of encounters (S2) or 20% of patients making up about half of the readmitted (S3). S2 was designed by trial to find a case in which equal weighting helps. Each scenario was run {{simulation:runs|i}} times.

The protocol was written and committed to version control before any evaluation patient was scored. It was not publicly registered. It lists what had been seen beforehand, including results in the discarded 15%. Reporting follows TRIPOD+AI where it applies [@tripod]. Analyses added later are marked post hoc.

## Results

### Patients

The evaluation included {{cohort:encounters|i}} encounters of {{cohort:patients|i}} patients, of whom {{cohort:positive_patients|i}} were readmitted patients (Table 1). Those with several encounters were {{cohort:multi_patients|p1}}% of patients and supplied {{cohort:multi_encounters|p1}}% of encounters. The readmission rate rose from {{cohort:strata/stratum=1/rate|p1}}% in patients with one encounter to {{cohort:strata/stratum=5+/rate|p1}}% in those with five or more. It was {{cohort:rate|p1}}% per encounter but {{cohort:patient_rate|p1}}% when each patient counted equally. Part of this link is built in, because a readmission often appears in the data as a further encounter.

**Table 1. Patients and encounters by number of encounters per patient.**

| Encounters per patient | Patients | Encounters | Readmitted patients | Encounters followed by readmission, % |
|---|---|---|---|---|
| 1 | {{cohort:strata/stratum=1/patients|i}} | {{cohort:strata/stratum=1/encounters|i}} | {{cohort:strata/stratum=1/positive_patients|i}} | {{cohort:strata/stratum=1/rate|p1}} |
| 2 | {{cohort:strata/stratum=2/patients|i}} | {{cohort:strata/stratum=2/encounters|i}} | {{cohort:strata/stratum=2/positive_patients|i}} | {{cohort:strata/stratum=2/rate|p1}} |
| 3 to 4 | {{cohort:strata/stratum=3-4/patients|i}} | {{cohort:strata/stratum=3-4/encounters|i}} | {{cohort:strata/stratum=3-4/positive_patients|i}} | {{cohort:strata/stratum=3-4/rate|p1}} |
| 5 or more | {{cohort:strata/stratum=5+/patients|i}} | {{cohort:strata/stratum=5+/encounters|i}} | {{cohort:strata/stratum=5+/positive_patients|i}} | {{cohort:strata/stratum=5+/rate|p1}} |
| All | {{cohort:patients|i}} | {{cohort:encounters|i}} | {{cohort:positive_patients|i}} | {{cohort:rate|p1}} |

### Weights in training

Encounter weighting found {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}}% of readmitted patients (95% CI {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/hi|p1}}) and equal weighting {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/est|p1}}% ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/hi|p1}}). The difference was {{primary:primary/est|p1}} percentage points ({{primary:primary/ci|p1}}), inside the 1-point margin on both sides. Over the 10 divisions it ranged from {{primary:primary/rep_range|p1}}. When the models were also refitted in each bootstrap sample, the interval was wider ({{posthoc:refit/primary/ci|p1}}) but still inside the margin. Gradient boosting gave {{primary:boost/primary/est|p1}} points ({{primary:boost/primary/ci|p1}}).

No planned alternative moved the result by as much as 1 point (Figure 1a, Table 2). Capping at two encounters added {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc|p1}} points ({{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc_hi|p1}}). The random-intercept model, whose estimated patient standard deviation was {{random_intercept:sd_mean|f2}}, added {{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/diff_enc|p1}}. The exploratory weighting that counted each readmitted patient once added {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc|p1}} points ({{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_hi|p1}}), mostly by spreading flags over more patients, and lowered AUROC per encounter from {{models:config=main&learner=logit&arm=encounter/auc_enc|f3}} to {{models:config=main&learner=logit&arm=positive_once/auc_enc|f3}}. With one flag per patient it added nothing ({{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc|p1}}; {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_hi|p1}}).

![**Figure 1. Effect of training weights on the proportion of readmitted patients found.** Each point is the difference from encounter weighting with the same number of flags; bars are 95% confidence intervals with models held fixed. The grey band is the preset margin of 1 percentage point. *Exploratory.](../07_Figures/figure1.png)

**Table 2. Training weights and flagging policies, logistic regression, flags for 10% of encounters.** O/E: observed divided by expected readmissions. Intervals for patients found are in the text and supplement; none were computed for the other columns.

| Training | Patients found, repeated flags, % | Patients found, one flag, % | Flags to a patient already flagged, % | AUROC per encounter | AUROC per patient | O/E per encounter | O/E per patient |
|---|---|---|---|---|---|---|---|
| Encounter | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=encounter/share_repeat|p1}} | {{models:config=main&learner=logit&arm=encounter/auc_enc|f3}} | {{models:config=main&learner=logit&arm=encounter/auc_pat|f3}} | {{models:config=main&learner=logit&arm=encounter/oe_enc|f2}} | {{models:config=main&learner=logit&arm=encounter/oe_pat|f2}} |
| Equal | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=equal/share_repeat|p1}} | {{models:config=main&learner=logit&arm=equal/auc_enc|f3}} | {{models:config=main&learner=logit&arm=equal/auc_pat|f3}} | {{models:config=main&learner=logit&arm=equal/oe_enc|f2}} | {{models:config=main&learner=logit&arm=equal/oe_pat|f2}} |
| Capped at 2 | {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=cap2&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=cap2/share_repeat|p1}} | {{models:config=main&learner=logit&arm=cap2/auc_enc|f3}} | {{models:config=main&learner=logit&arm=cap2/auc_pat|f3}} | {{models:config=main&learner=logit&arm=cap2/oe_enc|f2}} | {{models:config=main&learner=logit&arm=cap2/oe_pat|f2}} |
| One random encounter | {{yield:config=main&learner=logit&arm=one_random&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=one_random&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=one_random/share_repeat|p1}} | {{models:config=main&learner=logit&arm=one_random/auc_enc|f3}} | {{models:config=main&learner=logit&arm=one_random/auc_pat|f3}} | {{models:config=main&learner=logit&arm=one_random/oe_enc|f2}} | {{models:config=main&learner=logit&arm=one_random/oe_pat|f2}} |
| Average of 20 such models | {{yield:config=main&learner=logit&arm=resample20&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=resample20&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=resample20/share_repeat|p1}} | {{models:config=main&learner=logit&arm=resample20/auc_enc|f3}} | {{models:config=main&learner=logit&arm=resample20/auc_pat|f3}} | {{models:config=main&learner=logit&arm=resample20/oe_enc|f2}} | {{models:config=main&learner=logit&arm=resample20/oe_pat|f2}} |
| Random intercept | {{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=random_intercept&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=random_intercept/share_repeat|p1}} | {{models:config=main&learner=logit&arm=random_intercept/auc_enc|f3}} | {{models:config=main&learner=logit&arm=random_intercept/auc_pat|f3}} | {{models:config=main&learner=logit&arm=random_intercept/oe_enc|f2}} | {{models:config=main&learner=logit&arm=random_intercept/oe_pat|f2}} |
| First encounter only | {{yield:config=main&learner=logit&arm=first&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=first&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=first/share_repeat|p1}} | {{models:config=main&learner=logit&arm=first/auc_enc|f3}} | {{models:config=main&learner=logit&arm=first/auc_pat|f3}} | {{models:config=main&learner=logit&arm=first/oe_enc|f2}} | {{models:config=main&learner=logit&arm=first/oe_pat|f2}} |
| Readmitted patients once* | {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/est|p1}} | {{models:config=main&learner=logit&arm=positive_once/share_repeat|p1}} | {{models:config=main&learner=logit&arm=positive_once/auc_enc|f3}} | {{models:config=main&learner=logit&arm=positive_once/auc_pat|f3}} | {{models:config=main&learner=logit&arm=positive_once/oe_enc|f2}} | {{models:config=main&learner=logit&arm=positive_once/oe_pat|f2}} |

*Exploratory.

### Who received the flags

Flags were concentrated whichever weights were used. Patients with three or more encounters supplied {{reference:share_encounters_n3plus|p0}}% of encounters but received {{models:config=main&learner=logit&arm=encounter/share_n3plus|p0}}% of flags with encounter weights and {{models:config=main&learner=logit&arm=equal/share_n3plus|p0}}% with equal weights. Among readmitted patients, {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/est|p1}}% of those with five or more encounters were found, against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n1/est|p1}}% of those with one (Figure 2a). Equal weighting narrowed this gap only a little: the proportion found changed by {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/diff_enc|p1}} points in patients with one encounter ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/diff_enc_hi|p1}}) and by {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/diff_enc|p1}} points in those with five or more ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/diff_enc_hi|p1}}).

Prior-year counts explained much of the concentration. Without them, {{models:config=nohist&learner=logit&arm=encounter/share_n3plus|p0}}% of flags went to patients with three or more encounters, and AUROC per encounter fell from {{models:config=main&learner=logit&arm=encounter/auc_enc|f3}} to {{models:config=nohist&learner=logit&arm=encounter/auc_enc|f3}}. Yet with repeated flags these predictors did not clearly raise the number of distinct patients found ({{extra:history/logit_all/est|p1}} points, {{extra:history/logit_all/ci|p1}}; post hoc). With one flag per patient they added {{extra:history/logit_first/est|p1}} points ({{extra:history/logit_first/ci|p1}}). Without the counts, equal minus encounter weighting was {{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p2}} points ({{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p2}} to {{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p2}}), so the interval came close to the upper margin.

### Flagging policy

With encounter weights, allowing at most one flag per patient found {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/est|p1}}% of readmitted patients instead of {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}}%, a gain of {{primary:policy/est|p1}} points ({{primary:policy/ci|p1}}), or about {{extra:counts/gain|i}} more patients for {{extra:counts/flags|i}} flags. Gradient boosting gave {{primary:boost/policy/est|p1}} points ({{primary:boost/policy/ci|p1}}). Equal weighting added nothing under this policy either ({{primary:equal_under_first/est|p1}}; {{primary:equal_under_first/ci|p1}}) and with boosting was slightly worse ({{primary:boost/equal_under_first/est|p1}}; {{primary:boost/equal_under_first/ci|p1}}).

The gain had a price. Fewer flags were followed by readmission ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=ppv/est|p1}}% against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=ppv/est|p1}}%), and fewer positive encounters were caught ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=enc_sens/est|p1}}% against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=enc_sens/est|p1}}%). The proportion found fell from {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/est|p1}}% to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n5plus/est|p1}}% in patients with five or more encounters and rose in all others (Figure 2a). Repeat flags were often right: {{posthoc:flags/repeat_flags_ppv|p1}}% of them were followed by readmission, against {{posthoc:flags/first_flags_ppv|p1}}% of first flags and {{posthoc:flags/new_flags_ppv|p1}}% of the flags that the one-flag policy used instead (post hoc). They mostly identified people already found. A limit of two flags lay between, finding {{posthoc:cap_k/2/found|p1}}% of patients with {{posthoc:cap_k/2/ppv|p1}}% of flags followed by readmission (Figure 2b; post hoc).

The gain also depended on the prior-year counts: without them it was {{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} points ({{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}). Above all, it rested on the order of encounters. When the order within each patient was shuffled, it disappeared ({{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} points, {{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}). A one-flag policy works here because it flags at an early encounter, and early encounters are more often followed by another.

![**Figure 2. Who is found, and the price of limiting repeat flags.** Logistic regression, flags for 10% of encounters. (a) Bars are 95% confidence intervals; numbers of readmitted patients in brackets. (b) Post hoc: each point uses the same number of flags with a different limit per patient; the axes do not start at zero.](../07_Figures/figure2.png)

### Unit of evaluation

The same model looked different by unit. With encounter weights, {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=enc_sens/est|p1}}% of positive encounters but {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}}% of readmitted patients were found. AUROC was {{models:config=main&learner=logit&arm=encounter/auc_enc|f3}} per encounter and {{models:config=main&learner=logit&arm=encounter/auc_pat|f3}} per patient. Each way of training was calibrated on average only in its own unit. The encounter-weighted model predicted the right number of readmissions per encounter (O/E {{models:config=main&learner=logit&arm=encounter/oe_enc|f2}}) but too many when patients counted equally ({{models:config=main&learner=logit&arm=encounter/oe_pat|f2}}); equal weighting was the reverse ({{models:config=main&learner=logit&arm=equal/oe_enc|f2}} and {{models:config=main&learner=logit&arm=equal/oe_pat|f2}}). The ranking of the two approaches by AUROC also changed with the unit, though the differences were at most a few thousandths.

### Controls and sensitivity analyses

With shuffled identities, equal minus encounter weighting was {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p2}} points ({{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p2}} to {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p2}}) and the one-flag gain also vanished ({{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}}; {{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}). In simulation, equal weighting changed nothing when patients shared the same predictor effects (S0, S1), even when frequent attenders were at higher risk (Figure 3). When effects differed, it found {{simulation:S2/first/equal/diff|p1}} points more patients in S2, but only with one flag per patient; with repeated flags it found fewer ({{simulation:S2/all/equal/diff|p1}}), and in S3 it was worse under both policies.

Results were similar at budgets of 5% and 20%: equal minus encounter weighting was {{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc_hi|p1}}) and {{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc_hi|p1}}) points, and the one-flag gain {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=5&metric=found/diff_all|p1}} and {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=20&metric=found/diff_all|p1}}. Keeping encounters that ended in death or hospice made no difference ({{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}}; {{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}). Ranking by prior-year admissions alone found {{posthoc:prior_use/all/found/est|p1}}% of patients, {{posthoc:prior_use/all/model_minus_prior_use/est|p1}} points fewer than the model (post hoc).

![**Figure 3. Simulated data with known truth.** Mean difference over {{simulation:runs|i}} runs with 95% intervals for the mean. Equal weighting helps only when predictors act differently in a small group that supplies most encounters, and only with one flag per patient.](../07_Figures/figure3.png)

## Discussion

Weighting patients equally in training did not find more readmitted patients. The difference was close to zero, and an interval that allows for refitting stayed within 1 percentage point. This agrees with the earlier finding that resampling one visit per person did not help suicide prediction [@coley], and extends it to an outcome that counts patients and to a fixed number of flags.

The training data did favour frequently admitted patients, in the sense that they supplied more rows per person and received most of the flags. But weighting could not undo this, for two reasons. First, weights change the ranking mainly when the predictors act differently in frequent attenders and in others and the model cannot represent this. Our simulation shows that higher risk in frequent attenders is not enough. Second, these patients really were at higher risk, and prior admissions, which any good model uses, say so. Even where we built data to favour equal weighting, it helped only when repeat flags were also limited, and in another setting it did harm.

Equal weighting has a further drawback. A readmission usually creates another encounter, so weighting by the inverse of the number of encounters gives less weight to encounters that were followed by readmission. The resulting model predicts risk for a typical patient's typical encounter and here understated the number of readmissions per encounter by about a quarter. A hospital that reads these numbers as the risk after this discharge would be misled. This is not an error of the method, which answers a different question [@seaman; @williamson]. It means the unit must be chosen on purpose and stated.

The flagging policy had a larger effect. If the aim is to reach as many different people as possible once, limiting repeat flags serves it better than changing the training. If the aim is to act before as many readmissions as possible, repeat flags are the better use of the budget, since they were the flags most often followed by readmission. A single limit therefore moves resources from the most often admitted patients to others. Whether that is desirable depends on whether a first contact helps more than a further one, which these data cannot show. The post hoc finding that prior-year counts improved AUROC but not the number of distinct patients found with repeated flags points the same way: a better score per encounter need not mean more people reached. A recent study of the same dataset also examined prioritisation of 10% of patients, but built its cohort from each patient's first encounter, where the question of repeat flags does not arise [@timing].

This study has limitations. The most important concerns time. The dataset has no dates, and the gain from one flag per patient disappeared when encounter order was ignored. The order of identifiers fits the other evidence but is undocumented, and dated records are needed to confirm the result. In practice a limit would apply for a period, such as 90 days, and not for ever; we could not test this. The last recorded encounter of a patient is rarely followed by a recorded readmission, partly because the record ends there, which may favour policies that flag early. The data are from US hospitals before 2009, only patients with diabetes and stays of 1 to 14 days are included, and readmissions that did not meet the inclusion rules may appear only as a label. Hospitals are not identified. Discrimination was modest. Flag thresholds were set on the test data to equalise the budget, so a real system would miss its budget by some amount. The main intervals hold the models fixed, and the refitted interval rests on {{posthoc:refit/refits|i}} samples. We made many secondary comparisons without correction. Finally, no intervention was studied.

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

{{REFERENCES}}
