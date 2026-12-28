---
title: "Moving a sepsis alert between two hospitals: the threshold needed local re-tuning, the repeat-alert rule did not"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Does an alert keep to its workload when it changes hospital? A retrospective study of sepsis alert thresholds, cooldowns and review capacity. (2) Transporting alert policies, not only models.

**Keywords:** sepsis; clinical decision support; alert fatigue; external validation; intensive care; workload

## Abstract

**Objective.** To test whether an hourly sepsis alert tuned in one hospital keeps to its review workload and still alerts in time in another, and which part must be re-tuned.

**Methods.** Retrospective study of 40,336 intensive care records from two US hospital systems (PhysioNet/CinC Challenge 2019). A gradient-boosting model, alert threshold and repeat-alert rule were fitted in each hospital to a budget of 20 alerts per 100 patient-days and moved to the other. The primary outcome was the proportion of sepsis patients with a reviewed alert in the 12 hours up to onset, with reviews capped at the budget. A simulated shared queue compared ways of ordering reviews.

**Results.** Moved unchanged from A to B, the policy produced {{transfer:AtoB/arms/unchanged/workload|f1}} alerts per 100 patient-days, and from B to A {{transfer:BtoA/arms/unchanged/workload|f1}}. The difference in budget-adjusted timely detection from full local re-tuning was {{transfer:AtoB/primary/adjusted/est|p1}} percentage points (95% CI {{transfer:AtoB/primary/adjusted/ci|p1}}) and {{transfer:BtoA/primary/adjusted/est|p1}} points ({{transfer:BtoA/primary/adjusted/ci|p1}}). Re-tuning the threshold alone recovered all of this; a 12-hour cooldown was best in both hospitals. A few hundred local patients, without outcome labels, were enough to set the threshold. In the simulated queue, the order of review made little difference once the threshold was local, but mattered when a misplaced threshold flooded the queue.

**Conclusion.** An alert threshold should be reset to the local workload before use. This restores the workload but not the accuracy lost in transfer. No treatment benefit was studied.

## Introduction

A sepsis alert is more than a prediction model. It also has a threshold that decides when to alert, and usually a rule that decides how soon it may alert again for the same patient. Together these set how many patients staff must review and how many of those with sepsis are seen in time. When a hospital adopts an alert developed elsewhere, all three parts arrive together.

Sepsis models often perform worse in new hospitals. An external validation of a widely used proprietary model found that it missed two thirds of patients with sepsis while alerting on 18% of all hospitalised patients [@wong21]. Its performance varied across nine hospitals in one network [@lyons], and alert volumes shifted across 24 hospitals during the COVID-19 pandemic [@wong24h]. A later version can be fitted to local data [@currey] and has been validated in four health systems [@wong26]. In intensive care, a deep learning model tested across countries lost discrimination, which partly returned after fine-tuning on local data [@moor]. Shifts of this kind are expected whenever patients, practice or measurement differ [@finlayson].

Workload matters because repeated alerts wear people down. In primary care, clinicians accepted reminders less often the more they received in a visit and the more of them were repeats [@ancker]. Developers therefore suppress repeats: a circulatory failure alarm was silenced for 30 minutes after each alarm [@hyland], a sepsis system required three warnings within five hours [@sepsisai], and one evaluation muted alerts for eight hours [@tuttle]. The unit of evaluation also matters, since results per patient can look far better than results per prediction [@tuttle].

Two gaps remain. First, studies that fix the alert rate set it within one data source [@fedrate], and matched alert rates can still select different patients [@concord]. We found no study that moved a threshold and a suppression rule together between hospitals and measured workload and timeliness. Second, simulations show that limited staff capacity reduces the value of a model [@jung; @misic; @aplus], and net benefit weighs false alarms against true ones [@vickers], but neither says which waiting patient to review first after a transfer.

We asked whether an alert policy tuned in one hospital keeps its workload and timeliness in another, whether the threshold, the repeat-alert rule or both must be re-tuned, how many local patients that takes, and what changes when review capacity is fixed.

## Methods

### Data

We used the public training data of the PhysioNet/Computing in Cardiology Challenge 2019 [@reyna; @physionet]: {{cohort:A/patients|i}} intensive care records from hospital system A and {{cohort:B/patients|i}} from system B, with hourly vital signs, laboratory results and a sepsis label. The challenge defined onset from suspected infection (antibiotics and cultures) together with a two-point rise in the SOFA score. It left out stays shorter than 8 hours and onsets in the first 4 hours, and cut records at two weeks. Each record is called a patient here.

The label turns positive six hours before onset, so we placed onset six hours after the first positive hour. For patients whose label was already positive in the first recorded hour, the onset time is unknown. They stayed in model training and in the workload, but not in the denominator for timeliness; a sensitivity analysis included them.

Within each hospital, patients were divided at random into training (50%), validation (20%) and test (30%) sets. The validation set of the receiving hospital served as the local tuning sample.

### Models

The main model was gradient boosting (LightGBM 4.7.0) with four preset configurations and early stopping within the training patients. It predicted the hourly label from {{models:A_lgb/features|i}} features built only from current and earlier hours: last values, time since measurement, six-hour summaries, laboratory counts, age, sex, and hours in intensive care. A logistic regression with 40 features was the simple comparator. Length of stay was never used.

### Alert policies

An alert was due when the score reached the threshold and the repeat-alert rule allowed it. The rules were: every hour; a cooldown of 1, 4, 12 or 24 hours after an alert; or a new alert only if the odds had risen by half since the last. One alert meant one review.

The budget, fixed in advance, was 20 alerts per 100 patient-days, or four a day in a full 20-bed unit. For each rule, the threshold was the lowest that kept to the budget in the source validation set. The source policy used the rule that then detected most patients in time. We applied it in the other hospital (1) unchanged, (2) with the threshold re-tuned, (3) with the rule re-tuned, and (4) with both re-tuned. Re-tuning the threshold needs only alert counts; re-tuning the rule also needs to know who developed sepsis. We repeated tuning with random samples of 50 to 2,000 local patients.

### Outcomes

An alert was timely if it came between 12 hours before onset and the onset hour. An earlier alert did not count, but a repeat alert inside the window did.

The primary outcome was *budget-adjusted timely detection*. If a policy exceeded the budget, only the budgeted number of alerts could be reviewed, chosen at random: each alert was reviewed with probability equal to budget divided by workload. A policy under budget gained nothing for the unused reviews. We always report the raw figures beside it. The primary comparison was unchanged minus both re-tuned, separately in each direction; 5 percentage points was set in advance as meaningful, and a general claim required both directions. Confidence intervals came from 2,000 bootstrap samples of test patients, with the model and policy held fixed. We repeated the whole pipeline with five other random divisions of patients.

### Simulated review queue

Real scores were fed into a simulated unit. Patients drawn from the test set arrived at random at a rate that kept about 120 present, and one could be reviewed each hour, equal to the budget. A patient joined the queue on reaching an entry threshold and could rejoin 4 hours after a review. The entry threshold was moved unchanged from the source hospital, set locally (in both cases aiming for twice as many alerts as reviews), or absent, so that everyone was eligible. We compared reviewing first the highest score, the greatest six-hour rise, patients never reviewed, the longest wait, and a fixed-weight hybrid, with random order and an "oracle" that knew onset times as references. The outcome was the number of distinct sepsis patients reviewed in time per 100 review slots over 60 days. Each of 200 replicates resampled patients and arrivals; intervals are 2.5th to 97.5th percentiles. Half and double capacity were also simulated.

The protocol was written after feasibility work confined to training patients and before any validation or test patient was scored. It is an internal document: it was not publicly registered, and its timing rests on our own file record, because it entered version control only after the first results existed. Analyses added later are marked *post hoc*. Reporting follows TRIPOD+AI where it applies [@tripod].

## Results

### Patients and models

Sepsis was recorded in {{cohort:A/prevalence|p1}}% of patients in hospital A and {{cohort:B/prevalence|p1}}% in B (Table 1). The model separated hours before sepsis from other hours with an area under the curve (AUROC) of {{models:auroc_test/A_lgb_on_A|f2}} at home and {{models:auroc_test/A_lgb_on_B|f2}} after moving from A to B, and {{models:auroc_test/B_lgb_on_B|f2}} and {{models:auroc_test/B_lgb_on_A|f2}} from B to A. The best source rule was a 12-hour cooldown in both hospitals. At home, both policies kept to the budget and detected {{transfer:AtoB/home/adjusted|p0}}% (A) and {{transfer:BtoA/home/adjusted|p0}}% (B) of sepsis patients in time.

**Table 1. Patients.**

| | Hospital A | Hospital B |
|---|---|---|
| Patients | {{cohort:A/patients|i}} | {{cohort:B/patients|i}} |
| Patient-days recorded | {{cohort:A/patient_days|i}} | {{cohort:B/patient_days|i}} |
| Median age, years | {{cohort:A/age_median|f0}} | {{cohort:B/age_median|f0}} |
| Male, % | {{cohort:A/male|p0}} | {{cohort:B/male|p0}} |
| Median hours recorded | {{cohort:A/hours_median|f0}} | {{cohort:B/hours_median|f0}} |
| Sepsis, n (%) | {{cohort:A/septic|i}} ({{cohort:A/prevalence|p1}}) | {{cohort:B/septic|i}} ({{cohort:B/prevalence|p1}}) |
| Sepsis label positive in first hour, n | {{cohort:A/onset_unknown|i}} | {{cohort:B/onset_unknown|i}} |
| Test patients, n | {{cohort:A/split/test/patients|i}} | {{cohort:B/split/test/patients|i}} |
| Test patients with known sepsis onset, n | {{cohort:A/split/test/onset_known|i}} | {{cohort:B/split/test/onset_known|i}} |

### Moving the policy

The workload did not hold in either direction, and it moved in opposite ways (Table 2, Figure 1). From A to B the unchanged policy alerted too little: {{transfer:AtoB/arms/unchanged/workload|f1}} alerts per 100 patient-days. From B to A it alerted about three times as often as planned: {{transfer:BtoA/arms/unchanged/workload|f1}}.

Unchanged minus fully re-tuned, the difference in budget-adjusted timely detection was {{transfer:AtoB/primary/adjusted/est|p1}} percentage points from A to B (95% CI {{transfer:AtoB/primary/adjusted/ci|p1}}) and {{transfer:BtoA/primary/adjusted/est|p1}} points from B to A ({{transfer:BtoA/primary/adjusted/ci|p1}}). The first falls just short of the 5 points we had called meaningful, so the general claim about timeliness that we had planned to test is only partly supported. In five other divisions of the patients the difference was {{transfer:seeds/AtoB/diff_max|p1}} to {{transfer:seeds/AtoB/diff_min|p1}} points from A to B and {{transfer:seeds/BtoA/diff_max|p1}} to {{transfer:seeds/BtoA/diff_min|p1}} from B to A.

The loss from B to A is a loss under limited capacity. Had staff reviewed all of the extra alerts, {{transfer:BtoA/arms/unchanged/raw|p0}}% of sepsis patients would have been seen in time.

**Table 2. Alert policies in the receiving hospital (budget: 20 alerts per 100 patient-days).**

| Policy | Rule | Alerts per 100 patient-days | Timely, all alerts reviewed, % | Timely, budget-adjusted, % (95% CI) | Alerts per patient detected in time |
|---|---|---|---|---|---|
| **A to B** | | | | | |
| Unchanged | 12 h | {{transfer:AtoB/arms/unchanged/workload|f1}} | {{transfer:AtoB/arms/unchanged/raw|p1}} | {{transfer:AtoB/arms/unchanged/adjusted|p1}} ({{transfer:AtoB/arms/unchanged/adjusted_ci|p1}}) | {{transfer:AtoB/arms/unchanged/alerts_per_timely|f1}} |
| Threshold re-tuned | 12 h | {{transfer:AtoB/arms/threshold/workload|f1}} | {{transfer:AtoB/arms/threshold/raw|p1}} | {{transfer:AtoB/arms/threshold/adjusted|p1}} ({{transfer:AtoB/arms/threshold/adjusted_ci|p1}}) | {{transfer:AtoB/arms/threshold/alerts_per_timely|f1}} |
| Rule re-tuned | 12 h | {{transfer:AtoB/arms/rule/workload|f1}} | {{transfer:AtoB/arms/rule/raw|p1}} | {{transfer:AtoB/arms/rule/adjusted|p1}} ({{transfer:AtoB/arms/rule/adjusted_ci|p1}}) | {{transfer:AtoB/arms/rule/alerts_per_timely|f1}} |
| Both re-tuned | 12 h | {{transfer:AtoB/arms/both/workload|f1}} | {{transfer:AtoB/arms/both/raw|p1}} | {{transfer:AtoB/arms/both/adjusted|p1}} ({{transfer:AtoB/arms/both/adjusted_ci|p1}}) | {{transfer:AtoB/arms/both/alerts_per_timely|f1}} |
| Local model and policy | 12 h | {{transfer:AtoB/local_model/workload|f1}} | {{transfer:AtoB/local_model/raw|p1}} | {{transfer:AtoB/local_model/adjusted|p1}} ({{transfer:AtoB/local_model/adjusted_ci|p1}}) | {{transfer:AtoB/local_model/alerts_per_timely|f1}} |
| **B to A** | | | | | |
| Unchanged | 12 h | {{transfer:BtoA/arms/unchanged/workload|f1}} | {{transfer:BtoA/arms/unchanged/raw|p1}} | {{transfer:BtoA/arms/unchanged/adjusted|p1}} ({{transfer:BtoA/arms/unchanged/adjusted_ci|p1}}) | {{transfer:BtoA/arms/unchanged/alerts_per_timely|f1}} |
| Threshold re-tuned | 12 h | {{transfer:BtoA/arms/threshold/workload|f1}} | {{transfer:BtoA/arms/threshold/raw|p1}} | {{transfer:BtoA/arms/threshold/adjusted|p1}} ({{transfer:BtoA/arms/threshold/adjusted_ci|p1}}) | {{transfer:BtoA/arms/threshold/alerts_per_timely|f1}} |
| Rule re-tuned | Hourly | {{transfer:BtoA/arms/rule/workload|f1}} | {{transfer:BtoA/arms/rule/raw|p1}} | {{transfer:BtoA/arms/rule/adjusted|p1}} ({{transfer:BtoA/arms/rule/adjusted_ci|p1}}) | {{transfer:BtoA/arms/rule/alerts_per_timely|f1}} |
| Both re-tuned | 12 h | {{transfer:BtoA/arms/both/workload|f1}} | {{transfer:BtoA/arms/both/raw|p1}} | {{transfer:BtoA/arms/both/adjusted|p1}} ({{transfer:BtoA/arms/both/adjusted_ci|p1}}) | {{transfer:BtoA/arms/both/alerts_per_timely|f1}} |
| Local model and policy | 12 h | {{transfer:BtoA/local_model/workload|f1}} | {{transfer:BtoA/local_model/raw|p1}} | {{transfer:BtoA/local_model/adjusted|p1}} ({{transfer:BtoA/local_model/adjusted_ci|p1}}) | {{transfer:BtoA/local_model/alerts_per_timely|f1}} |

![**Figure 1. Workload and timely detection at home and after transfer.** Bars are 95% confidence intervals. The dashed line is the budget. The open circle shows timely detection if every alert, including those over budget, were reviewed.](../07_Figures/figure1.png)

### Which part to re-tune

Re-tuning the threshold alone gave the same policy as re-tuning both, because the 12-hour cooldown was again the best rule in the receiving hospital. Re-tuning only the rule did not help. From A to B it changed nothing. From B to A it chose hourly alerts, at {{transfer:BtoA/arms/rule/workload|i}} per 100 patient-days, an unusable policy that exposes a weakness of our outcome: when alerts are reviewed at random, a patient with many alerts has many chances. *Post hoc*, no cooldown could rescue the unchanged B threshold. Even one alert per stay came to {{posthoc:BtoA/workload_by_cooldown/1000000|f1}} per 100 patient-days, still over budget. A harsher penalty, in which all of a patient's alerts are reviewed or none, left the primary difference from B to A at {{posthoc:BtoA/patient_block_diff/est|p1}} points ({{posthoc:BtoA/patient_block_diff/ci|p1}}).

The rule mattered if the source hospital had started with a poor one (Table 3). With hourly alerts, re-tuning only the threshold detected {{factorial:direction=AtoB&source_rule=hourly&arm=threshold/adjusted|p0}}% (A to B) and {{factorial:direction=BtoA&source_rule=hourly&arm=threshold/adjusted|p0}}% (B to A) within budget, against {{transfer:AtoB/arms/both/adjusted|p0}}% and {{transfer:BtoA/arms/both/adjusted|p0}}% with a 12-hour cooldown. The better rule could have been identified in either hospital.

**Table 3. Timely detection within budget by repeat-alert rule, each at its locally re-tuned threshold, %.**

| Rule | A to B | B to A |
|---|---|---|
| Every hour | {{factorial:direction=AtoB&source_rule=hourly&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=hourly&arm=threshold/adjusted|p1}} |
| 1 h cooldown | {{factorial:direction=AtoB&source_rule=cool1&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=cool1&arm=threshold/adjusted|p1}} |
| 4 h cooldown | {{factorial:direction=AtoB&source_rule=cool4&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=cool4&arm=threshold/adjusted|p1}} |
| 12 h cooldown | {{factorial:direction=AtoB&source_rule=cool12&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=cool12&arm=threshold/adjusted|p1}} |
| 24 h cooldown | {{factorial:direction=AtoB&source_rule=cool24&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=cool24&arm=threshold/adjusted|p1}} |
| Only if risk rises | {{factorial:direction=AtoB&source_rule=rise&arm=threshold/adjusted|p1}} | {{factorial:direction=BtoA&source_rule=rise&arm=threshold/adjusted|p1}} |

The best cooldown followed our definition of timely. With a 6-hour window it was 4 hours, and when any alert before onset counted it was 24 hours, in both hospitals. In every such analysis the threshold, and not the rule, was what needed re-tuning (Supplement S1).

### How many local patients

With 100 local patients, the re-tuned threshold still overshot the budget by more than 10% in {{local_n:direction=AtoB&n=100&arm=threshold/over|p0}}% (A to B) and {{local_n:direction=BtoA&n=100&arm=threshold/over|p0}}% (B to A) of samples (Figure 2). With 500 it did so in {{local_n:direction=AtoB&n=500&arm=threshold/over|p0}}% and {{local_n:direction=BtoA&n=500&arm=threshold/over|p0}}%, and in no sample did it do worse than the unchanged policy on the primary outcome. From A to B, where the unchanged policy lost less, 50 patients were on average no better than leaving the policy alone. Re-tuning the rule as well never helped and, in small samples, slightly hurt.

![**Figure 2. Re-tuning the threshold with few local patients.** Mean and 95% range over 200 random samples of local patients. No outcome labels are needed for this step.](../07_Figures/figure2.png)

### What re-tuning did not fix

A model trained and tuned in the receiving hospital detected {{transfer:AtoB/local_model_vs_both/adjusted/est|p1}} (95% CI {{transfer:AtoB/local_model_vs_both/adjusted/ci|p1}}) and {{transfer:BtoA/local_model_vs_both/adjusted/est|p1}} ({{transfer:BtoA/local_model_vs_both/adjusted/ci|p1}}) percentage points more than the moved model with a fully re-tuned policy, at the same budget. Re-tuning restores the workload, not the lost discrimination.

Timely alerts were also rarely first alerts. After re-tuning, the first alert of the stay fell within 12 hours of onset in only {{transfer:AtoB/strict_first/both/in_window|p0}}% and {{transfer:BtoA/strict_first/both/in_window|p0}}% of sepsis patients; in {{transfer:AtoB/strict_first/both/earlier|p0}}% and {{transfer:BtoA/strict_first/both/earlier|p0}}% it came earlier. Most detections therefore depended on a repeat alert.

### Robustness

The direction of the result was the same with logistic regression (difference {{sensitivity:direction=AtoB&analysis=logit&arm=both/diff|p1}} and {{sensitivity:direction=BtoA&analysis=logit&arm=both/diff|p1}} points), without features that record when tests were done ({{sensitivity:direction=AtoB&analysis=notiming&arm=both/diff|p1}} and {{sensitivity:direction=BtoA&analysis=notiming&arm=both/diff|p1}}), at budgets of 10 and 40, and with other definitions of timely (Supplement S1). Alerts were concentrated in long stays: at home, hospital A's policy produced {{posthoc:AtoB/workload_by_hour/0-24/home|i}} alerts per 100 patient-days in the first day and {{posthoc:AtoB/workload_by_hour/72-336/home|i}} after the third. *Post hoc*, we therefore removed time in intensive care and all measurement-timing features from the model. It detected less, but the workload shifted in the same directions ({{noclock:AtoB/arms/unchanged/workload|f1}} and {{noclock:BtoA/arms/unchanged/workload|f1}}).

### Simulated queue

When the entry threshold was set locally, the order of review made little difference (Figure 3). Reviewing the highest score first found {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=highest/per100|f1}} (A to B) and {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=highest/per100|f1}} (B to A) sepsis patients in time per 100 slots; random order found {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=random/per100|f1}} and {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=random/per100|f1}}. Highest-score review spent {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=highest/repeat|p0}}% of its slots in hospital A on patients already seen.

Order mattered when the moved threshold flooded the queue. From B to A, an average of {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=random/queue|f0}} patients were waiting under random order. Highest score first then found {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/per100|f1}} per 100 slots, longest wait {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=wait/per100|f1}}, never-reviewed first {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=never/per100|f1}} and random order {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=random/per100|f1}}. The highest score beat random by {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/vs_random|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/vr_lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/vr_hi|f1}}). At this capacity it gave almost the same result with the source threshold, a local threshold or none, because only the top of the list is ever reached. A threshold that was too high did harm when staff had time to spare: from A to B at double capacity, only {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=highest/used_share|p0}}% of slots were used. The hybrid was not clearly better than the highest score in any setting. The oracle found up to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=oracle/per100|f1}} per 100 slots, so ranking by these scores left much undetected.

*Post hoc*, lengthening the pause after a review from 4 to 12 hours improved highest-score review with no threshold, by {{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff_hi|f1}}) and {{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff_hi|f1}}) patients per 100 slots.

![**Figure 3. Simulated review queue with one review an hour for about 120 patients.** Points are means and bars 95% ranges over 200 simulated 60-day periods. "Waiting" is the mean queue length under random order.](../07_Figures/figure3.png)

## Discussion

An alert policy tuned to an agreed workload did not keep it when moved between two hospital systems. It fell 40% short in one direction and ran to three times the budget in the other. Resetting the threshold to the local workload recovered everything that re-tuning the policy could recover. The cost of leaving it alone was clear in one direction and modest in the other. The repeat-alert rule could be left alone, provided it was a good one.

The result has a simple practical side. Setting a threshold to a workload needs no outcome labels. A hospital can run the model silently, count the alerts that each threshold would have produced, and choose. In our data a few hundred patients were enough for most samples to land near the budget, although 100 were not. A developer cannot do this from its own data. Our two directions gave opposite errors, so experience at one site would not have predicted the other.

The size of the workload shift was not explained by sepsis frequency alone. In both directions the moved model overestimated the average hourly risk (*post hoc*; predicted to labelled ratio {{posthoc:AtoB/risk_away/ratio|f1}} from A to B and {{posthoc:BtoA/risk_away/ratio|f1}} from B to A), yet from A to B it alerted less often. Alerts depend on the upper tail of the scores, not on the average, so checking or correcting average calibration would not guarantee the workload. The alert count itself should be checked.

Three cautions apply to the finding on cooldown. First, the best cooldown was tied to the timeliness window, and matched it when the window was 12 hours. A cooldown should be chosen from how long a review remains useful, which our data cannot say. Second, most timely alerts were repeats for patients already flagged. Whether staff would act on a repeat is unknown, and evidence on repeated alerts suggests they may be less likely to [@ancker]. Third, a cooldown is blind to change: a patient who worsens an hour after a review waits.

The queue results suggest that a fixed review list and a threshold solve the same problem in different ways. If a team reviews a fixed number of patients from the top of a ranked list, a misplaced threshold does little harm, as long as it is low enough to keep the list full. If a low threshold floods a queue handled in order of arrival, the result is little better than chance. Always reviewing the highest score is not efficient by itself, since it returns to the same patients. These results come from a simulation with constant staffing and equal review times.

This study has other limitations. There were only two hospital systems, both in the United States, with historical intensive care data, so the result shows that workload can shift, not how much it usually does. The sepsis definition depends partly on clinicians ordering cultures and antibiotics, so some patients may already have been recognised when an alert came. Records of patients with sepsis end at most three hours after onset, which removes their later alerts from the workload. Budgeted review at random is a simplification, and our primary outcome was too lenient to rules that alert very often, as described above. Intervals hold the model and policy fixed; the repeated divisions show that other variation is considerable. Hourly scores are assumed to be available without delay. We did not study clinicians' responses, treatment or patient outcomes, and nothing here shows that earlier review helps.

In conclusion, moving a sepsis alert between two hospital systems changed its workload by a large amount, and in opposite directions. The threshold should be reset to the local workload before an alert is switched on, and a model that has lost accuracy in transfer needs more than that.

## Data availability

The data are public: PhysioNet/Computing in Cardiology Challenge 2019, version 1.0.0 (https://physionet.org/content/challenge-2019/1.0.0/), under the licence stated there. No raw data are redistributed.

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

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. The same system wrote separate checking programs for the alert results and the queue. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

{{REFERENCES}}
