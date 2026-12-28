=== README.md
# P12. Moving a sepsis alert between hospitals: threshold, cooldown and review capacity
Tunes an hourly sepsis alert in one hospital, moves it to another, and measures workload and timely detection. Adds a simulated shared review queue.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Reuse:** `04_Code/common.py` (alert rules, tuning, scoring), `04_Code/04_queue.py` (queue)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Web, PubMed, Crossref and arXiv searches; eight closest papers compared, mostly from abstracts or extracts |
| Protocol | v1.0 hashed by the analysis program before any validation or test patient was scored, but committed to git only after the first results existed (see PROTOCOL.md); addendum lists one correction, one weakness of the primary outcome, six post hoc analyses |
| Analysis | Complete |
| Verification | Alert results and queue reproduced by separately written code from the same AI system; no human verification |
| Manuscript | Drafted |
| Open | Author's own check, author statements, ethics determination, public code link, target journal's rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: PROCEED** (two proposals merged).

**Already known.** Sepsis models lose accuracy in new hospitals (Wong 2021, Moor 2023). Alert volumes differ between hospitals (Wong 2021, 24 hospitals). Repeats can be muted (Hyland 2020, Tuttle 2026). Capacity limits reduce benefit (Jung 2021, Mišić 2021). Models can be compared at a fixed alert rate (Jin 2026).

**Not found.** A study that moves a tuned threshold and repeat-alert rule together between hospitals, reports the workload that results, and separates which part needs re-tuning and how many local patients that takes; or a comparison of review orders after such a move.

**Defensible contribution.** (1) Workload error in both directions, with opposite signs. (2) Threshold re-tuning alone suffices when the rule is sound, and needs no labels. (3) Review order matters mainly when a misplaced threshold floods the queue.

**Closest threat.** Jin 2026 uses the same data, both transfer directions and a fixed alert rate, but by our reading reports the alert rate only for MIMIC-IV and has no cooldown. **Read it in full before submission.** Also locate ARBITER (IEEE Internet of Things Journal 2026, 10.1109/jiot.2026.3761824): its title mentions alert-budget control for sepsis on heterogeneous monitoring; no abstract was available to us.

**Search limits.** Searches on 2026-12-28; no subscription databases; many papers read as abstracts or machine extracts.
=== DATA_PROVENANCE.md
# Data provenance
| | |
|---|---|
| Source | PhysioNet/Computing in Cardiology Challenge 2019, version 1.0.0, training sets A and B |
| Obtained from | https://physionet-open.s3.amazonaws.com/challenge-2019/1.0.0/ (official AWS mirror), 2026-12-28 |
| Licence | The LICENSE.txt in the release is the Open Database License (ODbL) with a second licence for contents to be confirmed. **Author: read the file and the project page before redistributing anything derived** |
| Cite | 10.1097/CCM.0000000000004145 and 10.1161/01.CIR.101.23.e215 |
| Files | A: {{download:A/files|i}}; B: {{download:B/files|i}} |
| Integrity | The release publishes SHA-256 values only for the licence and two diagrams. Each record was checked against the MD5 (ETag) reported by the mirror: {{download:A/md5_ok|i}} and {{download:B/md5_ok|i}} matched. This shows complete transfer, not agreement with PhysioNet's own site. Fingerprints of the file lists are in `05_Results/download.json` |
| Privacy | De-identified, public. No raw data are stored in this folder |

**Rules applied.** Onset = first positive label hour + 6. Label positive in the first recorded hour ({{cohort:A/onset_unknown|i}} in A, {{cohort:B/onset_unknown|i}} in B): onset unknown, kept in training and workload, left out of the timeliness denominator. Records of patients with sepsis end at most {{cohort:A/rows_after_onset_max|i}} hours after onset. No record was excluded.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly preregistered.

- **Unit:** patient (one intensive care record).
- **Primary outcome:** budget-adjusted timely detection at 20 alerts per 100 patient-days; if workload W exceeds budget B, each alert is reviewed with probability B/W.
- **Primary comparison:** unchanged minus both re-tuned, each direction separately, no pooling. A general claim needs both.
- **Interval:** 2,000 paired bootstrap samples of test patients; model and policy fixed. Five further random divisions show other variation.
- **Meaningful difference:** 5 percentage points.
- **Queue:** 200 replicates (100 for other capacities), each resampling patients and arrivals; percentile ranges.
- **Multiplicity:** two primary contrasts, one per direction; the rest is descriptive.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs pandoc, internet access and about 3 GB of memory. Set `WORK` to choose the working folder. The times in `run_all.sh` are estimates from a shared machine.

| Script | Produces |
|---|---|
| 00_download.py, 01_prepare.py | Records, split, features; `download.json`, `cohort.json` |
| 02_models.py | Scores; `models*.json`; locks the protocol hash |
| 03_policies.py | `transfer.json`, `factorial.csv`, `local_n.csv`, `budgets.csv`, `sensitivity.csv`, `seeds.csv` |
| 04_queue.py, 05_queue_summary.py | `queue.csv` |
| 06, 07, 08 | Post hoc results |
| 09_figures.py | Figures 1 to 3 |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. All result values matched (relative tolerance 1e-6) except one: the test AUROC of the hospital B logistic model on hospital A differed in the sixth decimal (0.693601 and 0.693603). The cause was not established. The manuscript text was identical. It ran on the same computer, by the same AI system. The rerun wrote a new `protocol_lock.json`, because the old one had been deleted; the saved lock file matches `02_Protocol/PROTOCOL_v1.0.md`. `02_models.py` writes the hash only if none exists.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study, with separately written programs. This is not verification by a second person, nor by a separate agent.

| Check | Result |
|---|---|
| Alert rules, onset rule and scoring on hand-made cases | All 8 pass |
| Workload, raw and adjusted detection of all 8 transferred policies, recomputed from raw label files with plain loops | Largest difference below 0.000001 |
| Future data in features: 200 records per hospital cut at a random hour | {{leakage:A/differ_when_future_removed|i}} and {{leakage:B/differ_when_future_removed|i}} differ |
| Same test with records deliberately reversed | {{leakage:A/differ_when_deliberately_broken|i}} and {{leakage:B/differ_when_deliberately_broken|i}} of 200 differ, as they should |
| Null: onsets shuffled between patients | Timely detection falls from {{transfer:AtoB/arms/both/raw|p0}}% to {{validation:transfer/AtoB/null_shuffled_onsets|p0}}% (A to B) and from {{transfer:BtoA/arms/both/raw|p0}}% to {{validation:transfer/BtoA/null_shuffled_onsets|p0}}% (B to A) |
| Broken: label start used as onset | Changes to {{validation:transfer/AtoB/broken_label_as_onset|p0}}% and {{validation:transfer/BtoA/broken_label_as_onset|p0}}% |
| Second queue simulator, 25 replicates, 28 settings | Identical where order has no ties; elsewhere means differ by at most about 0.3 per 100 slots, from random tie-breaking |
| Queue, broken: only the onset hour counts | {{queue_check:broken/correct|f1}} falls to {{queue_check:broken/onset_hour_only|f1}} |

**A bug found this way.** The feature code failed on single records shorter than the look-back. Corrected; it could not affect the full-data run.

**Shared pieces.** The checks used the study's scores, thresholds, patient split and (for the queue) arrival draws.

**Not checked independently:** model fitting, choice of thresholds, bootstrap intervals, local-sample experiment, double and half capacity, the 12 h pause, figures.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain budget-adjusted timely detection without notes.
- [ ] As a clinician: is 12 hours before onset up to onset a sensible "timely"? The best cooldown depends on it.
- [ ] Is 20 reviews per 100 patient-days realistic for a unit you know?
- [ ] Open five records with sepsis and find the onset by hand.
- [ ] Read Jin 2026, Moor 2023, Reyna 2020 and Tuttle 2026 in full, and locate ARBITER (IEEE Internet of Things Journal 2026).
- [ ] Read the licence file of the dataset.
- [ ] Rerun at least `03_policies.py` and `06_Validation/independent_check.py`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Decide whether you agree with how the A to B result (just under the preset 5 points) is described.
- [ ] Check every reference against its DOI.
- [ ] Obtain an institutional determination on human-subjects review.
- [ ] Complete funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** If a hospital switches on a sepsis alert tuned elsewhere, will it create the agreed amount of work and still warn in time?
2. **Why it matters.** Too many alerts are ignored; too few miss patients.
3. **What was known.** Sepsis models lose accuracy in new hospitals, and alert volumes vary.
4. **What is new.** We moved the whole alert policy, not only the model, and separated which part must be reset.
5. **Data.** 40,336 public intensive care records from two US hospital systems.
6. **Analyses.** Tuned to 20 alerts per 100 patient-days in one hospital, tested in the other, both ways. Then a simulated team reviewing one patient an hour.
7. **Why these.** Staff time is limited, so detection only counts if someone can look.
8. **Findings.** The workload went from 20 to {{transfer:AtoB/arms/unchanged/workload|i}} one way and {{transfer:BtoA/arms/unchanged/workload|i}} the other. Within the budget, timely detection was {{transfer:AtoB/arms/unchanged/adjusted|p0}}% unchanged against {{transfer:AtoB/arms/both/adjusted|p0}}% re-tuned (A to B), and {{transfer:BtoA/arms/unchanged/adjusted|p0}}% against {{transfer:BtoA/arms/both/adjusted|p0}}% (B to A). Resetting the threshold was enough. The order of review made little difference unless the queue was flooded.
9. **Main limitations.** Two hospitals, historical data, simulated reviewers, no outcomes of care.
10. **What could invalidate it.** If "timely" were defined differently the best cooldown changes; the need to reset the threshold did not.
11. **Independently reproduced.** Alert counts and detection, and the queue, by second programs from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggested order: JAMIA; Applied Clinical Informatics; Critical Care Explorations. Fit, limits and fees were not checked.
14. **Fees.** Not verified. Check each journal's site.
15. **Expect these objections.** "Only two hospitals." "Your metric rewards many alerts." "Cooldown equals your window." Answers are in `12_Peer_Review/internal_review.md`.
=== PUBLICATION_STRATEGY.md
# Publication strategy
Candidate journals, from general knowledge and **not verified** for this project: Journal of the American Medical Informatics Association, Applied Clinical Informatics, Critical Care Explorations. Check scope, word limits, AI policy, reference style and fees on each journal's site before choosing.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Methods | Two hospitals cannot show how much workload usually shifts | Major | Agreed and stated. The claim is that it can shift, both ways |
| 2 | Statistician | A to B misses the preset 5-point margin | Major | Said in Results and Discussion. Five other divisions gave {{transfer:seeds/AtoB/diff_max|p1}} to {{transfer:seeds/AtoB/diff_min|p1}} points; the main split is not replaced |
| 3 | Statistician | The primary outcome rewards rules that alert constantly | Major | True, disclosed. A harsher penalty and a rule search limited to the budget were added post hoc; conclusions hold |
| 4 | Clinician | A 12 h cooldown wins because the window is 12 h | Major | Shown directly: 4 h wins with a 6 h window, 24 h when any earlier alert counts. The paper does not recommend a particular cooldown |
| 5 | Clinician | "Timely" alerts are mostly repeats | Major | Reported in Results with the stricter first-alert figures |
| 6 | Clinician | Alerts may follow recognition by staff | Major | **Not resolved.** The data have no order times. Stated as a limitation |
| 7 | Data scientist | The model learns time in the unit | Moderate | Repeated without any clock or measurement features; same direction |
| 8 | Data scientist | Recalibration would fix it | Moderate | Any monotone recalibration equals a threshold change; average risk was overestimated in both directions while workload moved in opposite ones |
| 9 | Operations | Constant staffing and equal review times | Moderate | Stated; half and double capacity in the supplement |
| 10 | Informatician | Stronger models exist | Moderate | The question is about policy transfer; logistic regression gave the same direction |
| 12 | Integrity | The protocol entered git after the first results | Moderate | True; disclosed in PROTOCOL.md. Only a self-written hash and time stamp support the order |
| 11 | Editor | Jin 2026 is close | Major | Compared in NOVELTY_ASSESSMENT.md; author must read it in full |

**Recommendation:** a sound, modest paper. Items 6 and 11 matter most before submission. A third hospital would strengthen it more than any further analysis.
=== 10_Supplement/supplement.md
# Supplement

## S1. Sensitivity analyses
Budget-adjusted timely detection, %. The rule shown is the best in the source hospital; in all of these rows it was also the best in the receiving hospital, so re-tuning the threshold alone equals re-tuning both. Difference: unchanged minus re-tuned, percentage points (95% CI).

| Analysis | Direction | Rule | Alerts per 100 patient-days, unchanged | Unchanged | Re-tuned | Difference |
|---|---|---|---|---|---|---|
| Budget 10 | A to B | 12 h | {{budgets:budget=10&direction=AtoB&arm=unchanged/workload|f1}} | {{budgets:budget=10&direction=AtoB&arm=unchanged/adjusted|p1}} | {{budgets:budget=10&direction=AtoB&arm=both/adjusted|p1}} | {{budgets:budget=10&direction=AtoB&arm=both/diff|p1}} ({{budgets:budget=10&direction=AtoB&arm=both/diff_lo|p1}} to {{budgets:budget=10&direction=AtoB&arm=both/diff_hi|p1}}) |
| Budget 10 | B to A | 12 h | {{budgets:budget=10&direction=BtoA&arm=unchanged/workload|f1}} | {{budgets:budget=10&direction=BtoA&arm=unchanged/adjusted|p1}} | {{budgets:budget=10&direction=BtoA&arm=both/adjusted|p1}} | {{budgets:budget=10&direction=BtoA&arm=both/diff|p1}} ({{budgets:budget=10&direction=BtoA&arm=both/diff_lo|p1}} to {{budgets:budget=10&direction=BtoA&arm=both/diff_hi|p1}}) |
| Budget 20 (main) | A to B | 12 h | {{budgets:budget=20&direction=AtoB&arm=unchanged/workload|f1}} | {{budgets:budget=20&direction=AtoB&arm=unchanged/adjusted|p1}} | {{budgets:budget=20&direction=AtoB&arm=both/adjusted|p1}} | {{budgets:budget=20&direction=AtoB&arm=both/diff|p1}} ({{budgets:budget=20&direction=AtoB&arm=both/diff_lo|p1}} to {{budgets:budget=20&direction=AtoB&arm=both/diff_hi|p1}}) |
| Budget 20 (main) | B to A | 12 h | {{budgets:budget=20&direction=BtoA&arm=unchanged/workload|f1}} | {{budgets:budget=20&direction=BtoA&arm=unchanged/adjusted|p1}} | {{budgets:budget=20&direction=BtoA&arm=both/adjusted|p1}} | {{budgets:budget=20&direction=BtoA&arm=both/diff|p1}} ({{budgets:budget=20&direction=BtoA&arm=both/diff_lo|p1}} to {{budgets:budget=20&direction=BtoA&arm=both/diff_hi|p1}}) |
| Budget 40 | A to B | 12 h | {{budgets:budget=40&direction=AtoB&arm=unchanged/workload|f1}} | {{budgets:budget=40&direction=AtoB&arm=unchanged/adjusted|p1}} | {{budgets:budget=40&direction=AtoB&arm=both/adjusted|p1}} | {{budgets:budget=40&direction=AtoB&arm=both/diff|p1}} ({{budgets:budget=40&direction=AtoB&arm=both/diff_lo|p1}} to {{budgets:budget=40&direction=AtoB&arm=both/diff_hi|p1}}) |
| Budget 40 | B to A | 12 h | {{budgets:budget=40&direction=BtoA&arm=unchanged/workload|f1}} | {{budgets:budget=40&direction=BtoA&arm=unchanged/adjusted|p1}} | {{budgets:budget=40&direction=BtoA&arm=both/adjusted|p1}} | {{budgets:budget=40&direction=BtoA&arm=both/diff|p1}} ({{budgets:budget=40&direction=BtoA&arm=both/diff_lo|p1}} to {{budgets:budget=40&direction=BtoA&arm=both/diff_hi|p1}}) |
| Logistic regression | A to B | 12 h | {{sensitivity:analysis=logit&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=logit&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=logit&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=logit&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=logit&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=logit&direction=AtoB&arm=both/diff_hi|p1}}) |
| Logistic regression | B to A | 12 h | {{sensitivity:analysis=logit&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=logit&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=logit&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=logit&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=logit&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=logit&direction=BtoA&arm=both/diff_hi|p1}}) |
| No test-timing features | A to B | 12 h | {{sensitivity:analysis=notiming&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=notiming&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=notiming&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=notiming&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=notiming&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=notiming&direction=AtoB&arm=both/diff_hi|p1}}) |
| No test-timing features | B to A | 12 h | {{sensitivity:analysis=notiming&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=notiming&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=notiming&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=notiming&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=notiming&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=notiming&direction=BtoA&arm=both/diff_hi|p1}}) |
| 6 h before to onset | A to B | 4 h | {{sensitivity:analysis=window6&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=window6&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=window6&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=window6&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=window6&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=window6&direction=AtoB&arm=both/diff_hi|p1}}) |
| 6 h before to onset | B to A | 4 h | {{sensitivity:analysis=window6&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=window6&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=window6&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=window6&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=window6&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=window6&direction=BtoA&arm=both/diff_hi|p1}}) |
| 12 h before to 3 h after | A to B | 12 h | {{sensitivity:analysis=window12to3&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=window12to3&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=window12to3&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=window12to3&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=window12to3&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=window12to3&direction=AtoB&arm=both/diff_hi|p1}}) |
| 12 h before to 3 h after | B to A | 12 h | {{sensitivity:analysis=window12to3&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=window12to3&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=window12to3&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=window12to3&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=window12to3&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=window12to3&direction=BtoA&arm=both/diff_hi|p1}}) |
| Any time before onset | A to B | 24 h | {{sensitivity:analysis=any_before&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=any_before&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=any_before&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=any_before&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=any_before&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=any_before&direction=AtoB&arm=both/diff_hi|p1}}) |
| Any time before onset | B to A | 24 h | {{sensitivity:analysis=any_before&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=any_before&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=any_before&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=any_before&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=any_before&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=any_before&direction=BtoA&arm=both/diff_hi|p1}}) |
| Unknown onsets included | A to B | 12 h | {{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=unchanged/workload|f1}} | {{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=both/adjusted|p1}} | {{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=both/diff|p1}} ({{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=both/diff_lo|p1}} to {{sensitivity:analysis=onset_unknown_row6&direction=AtoB&arm=both/diff_hi|p1}}) |
| Unknown onsets included | B to A | 12 h | {{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=unchanged/workload|f1}} | {{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=unchanged/adjusted|p1}} | {{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=both/adjusted|p1}} | {{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=both/diff|p1}} ({{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=both/diff_lo|p1}} to {{sensitivity:analysis=onset_unknown_row6&direction=BtoA&arm=both/diff_hi|p1}}) |

Without clock and measurement features (*post hoc*):

| Direction | Alerts, unchanged | Unchanged | Re-tuned | Difference |
|---|---|---|---|---|
| A to B | {{noclock:AtoB/arms/unchanged/workload|f1}} | {{noclock:AtoB/arms/unchanged/adjusted|p1}} | {{noclock:AtoB/arms/both/adjusted|p1}} | {{noclock:AtoB/diff/adjusted/est|p1}} ({{noclock:AtoB/diff/adjusted/ci|p1}}) |
| B to A | {{noclock:BtoA/arms/unchanged/workload|f1}} | {{noclock:BtoA/arms/unchanged/adjusted|p1}} | {{noclock:BtoA/arms/both/adjusted|p1}} | {{noclock:BtoA/diff/adjusted/est|p1}} ({{noclock:BtoA/diff/adjusted/ci|p1}}) |

## S2. Discrimination (AUROC, test patients, hourly)
| Model | A at home | A in B | B at home | B in A |
|---|---|---|---|---|
| Gradient boosting | {{models:auroc_test/A_lgb_on_A|f3}} | {{models:auroc_test/A_lgb_on_B|f3}} | {{models:auroc_test/B_lgb_on_B|f3}} | {{models:auroc_test/B_lgb_on_A|f3}} |
| Without test-timing features | {{models:auroc_test/A_notiming_on_A|f3}} | {{models:auroc_test/A_notiming_on_B|f3}} | {{models:auroc_test/B_notiming_on_B|f3}} | {{models:auroc_test/B_notiming_on_A|f3}} |
| Without clock or test-timing features | {{noclock:auroc_test/A_on_A|f3}} | {{noclock:auroc_test/A_on_B|f3}} | {{noclock:auroc_test/B_on_B|f3}} | {{noclock:auroc_test/B_on_A|f3}} |
| Logistic regression | {{models:auroc_test/A_logit_on_A|f3}} | {{models:auroc_test/A_logit_on_B|f3}} | {{models:auroc_test/B_logit_on_B|f3}} | {{models:auroc_test/B_logit_on_A|f3}} |

## S3. Workload at the unchanged threshold by cooldown (*post hoc*)
Alerts per 100 patient-days; budget 20.

| Cooldown | A to B | B to A |
|---|---|---|
| None | {{posthoc:AtoB/workload_by_cooldown/0|f1}} | {{posthoc:BtoA/workload_by_cooldown/0|f1}} |
| 4 h | {{posthoc:AtoB/workload_by_cooldown/4|f1}} | {{posthoc:BtoA/workload_by_cooldown/4|f1}} |
| 12 h | {{posthoc:AtoB/workload_by_cooldown/12|f1}} | {{posthoc:BtoA/workload_by_cooldown/12|f1}} |
| 24 h | {{posthoc:AtoB/workload_by_cooldown/24|f1}} | {{posthoc:BtoA/workload_by_cooldown/24|f1}} |
| 72 h | {{posthoc:AtoB/workload_by_cooldown/72|f1}} | {{posthoc:BtoA/workload_by_cooldown/72|f1}} |
| One alert per stay | {{posthoc:AtoB/workload_by_cooldown/1000000|f1}} | {{posthoc:BtoA/workload_by_cooldown/1000000|f1}} |

From B to A no rule kept the budget at the unchanged threshold. The rule with least workload (24 h) gave {{posthoc:BtoA/rule_within_budget/workload|f1}} alerts and {{posthoc:BtoA/rule_within_budget/adjusted|p1}}% budget-adjusted timely detection.

## S4. Simulated queue
Sepsis patients reviewed in time per 100 slots, mean (95% range).

**A to B, 0.5 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=0.5&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=0.5&scenario=S3&order=oracle/hi|f1}}) |

**A to B, 1 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=1.0&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=1.0&scenario=S3&order=oracle/hi|f1}}) |

**A to B, 2 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=highest/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=highest/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=rise/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=rise/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=wait/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=wait/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=never/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=never/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=never/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=random/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=random/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=random/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=AtoB&capacity=2.0&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=AtoB&capacity=2.0&scenario=S3&order=oracle/hi|f1}}) |

**B to A, 0.5 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=0.5&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=0.5&scenario=S3&order=oracle/hi|f1}}) |

**B to A, 1 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=1.0&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=1.0&scenario=S3&order=oracle/hi|f1}}) |

**B to A, 2 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=highest/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=highest/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=highest/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=highest/hi|f1}}) |
| Hybrid | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=hybrid/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=hybrid/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=hybrid/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=hybrid/hi|f1}}) |
| Greatest rise | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=rise/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=rise/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=rise/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=rise/hi|f1}}) |
| Longest wait | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=wait/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=wait/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=wait/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=wait/hi|f1}}) |
| Never reviewed first | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=never/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=never/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=never/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=never/hi|f1}}) |
| Random | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=random/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=random/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=random/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=random/hi|f1}}) |
| Oracle | {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S1&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S1&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S2&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S2&order=oracle/hi|f1}}) | {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=oracle/per100|f1}} ({{queue:direction=BtoA&capacity=2.0&scenario=S3&order=oracle/lo|f1}} to {{queue:direction=BtoA&capacity=2.0&scenario=S3&order=oracle/hi|f1}}) |

## S5. Queue with a 12 h pause after each review (*post hoc*, one review an hour)
| Direction | Entry threshold | Order | 4 h pause | 12 h pause | Difference (95% range) |
|---|---|---|---|---|---|
| A to B | Source | Highest score | {{queue_lockout:direction=AtoB&scenario=S1&order=highest/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=highest/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=highest/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S1&order=highest/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S1&order=highest/diff_hi|f1}}) |
| A to B | Source | Hybrid | {{queue_lockout:direction=AtoB&scenario=S1&order=hybrid/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=hybrid/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=hybrid/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S1&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S1&order=hybrid/diff_hi|f1}}) |
| A to B | Source | Longest wait | {{queue_lockout:direction=AtoB&scenario=S1&order=wait/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=wait/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=wait/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S1&order=wait/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S1&order=wait/diff_hi|f1}}) |
| A to B | Source | Random | {{queue_lockout:direction=AtoB&scenario=S1&order=random/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=random/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S1&order=random/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S1&order=random/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S1&order=random/diff_hi|f1}}) |
| A to B | Local | Highest score | {{queue_lockout:direction=AtoB&scenario=S2&order=highest/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=highest/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=highest/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S2&order=highest/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S2&order=highest/diff_hi|f1}}) |
| A to B | Local | Hybrid | {{queue_lockout:direction=AtoB&scenario=S2&order=hybrid/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=hybrid/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=hybrid/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S2&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S2&order=hybrid/diff_hi|f1}}) |
| A to B | Local | Longest wait | {{queue_lockout:direction=AtoB&scenario=S2&order=wait/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=wait/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=wait/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S2&order=wait/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S2&order=wait/diff_hi|f1}}) |
| A to B | Local | Random | {{queue_lockout:direction=AtoB&scenario=S2&order=random/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=random/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S2&order=random/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S2&order=random/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S2&order=random/diff_hi|f1}}) |
| A to B | None | Highest score | {{queue_lockout:direction=AtoB&scenario=S3&order=highest/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=highest/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S3&order=highest/diff_hi|f1}}) |
| A to B | None | Hybrid | {{queue_lockout:direction=AtoB&scenario=S3&order=hybrid/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=hybrid/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=hybrid/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S3&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S3&order=hybrid/diff_hi|f1}}) |
| A to B | None | Longest wait | {{queue_lockout:direction=AtoB&scenario=S3&order=wait/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=wait/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=wait/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S3&order=wait/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S3&order=wait/diff_hi|f1}}) |
| A to B | None | Random | {{queue_lockout:direction=AtoB&scenario=S3&order=random/lock4|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=random/lock12|f1}} | {{queue_lockout:direction=AtoB&scenario=S3&order=random/diff|f1}} ({{queue_lockout:direction=AtoB&scenario=S3&order=random/diff_lo|f1}} to {{queue_lockout:direction=AtoB&scenario=S3&order=random/diff_hi|f1}}) |
| B to A | Source | Highest score | {{queue_lockout:direction=BtoA&scenario=S1&order=highest/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=highest/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=highest/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S1&order=highest/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S1&order=highest/diff_hi|f1}}) |
| B to A | Source | Hybrid | {{queue_lockout:direction=BtoA&scenario=S1&order=hybrid/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=hybrid/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=hybrid/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S1&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S1&order=hybrid/diff_hi|f1}}) |
| B to A | Source | Longest wait | {{queue_lockout:direction=BtoA&scenario=S1&order=wait/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=wait/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=wait/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S1&order=wait/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S1&order=wait/diff_hi|f1}}) |
| B to A | Source | Random | {{queue_lockout:direction=BtoA&scenario=S1&order=random/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=random/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S1&order=random/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S1&order=random/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S1&order=random/diff_hi|f1}}) |
| B to A | Local | Highest score | {{queue_lockout:direction=BtoA&scenario=S2&order=highest/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=highest/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=highest/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S2&order=highest/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S2&order=highest/diff_hi|f1}}) |
| B to A | Local | Hybrid | {{queue_lockout:direction=BtoA&scenario=S2&order=hybrid/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=hybrid/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=hybrid/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S2&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S2&order=hybrid/diff_hi|f1}}) |
| B to A | Local | Longest wait | {{queue_lockout:direction=BtoA&scenario=S2&order=wait/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=wait/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=wait/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S2&order=wait/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S2&order=wait/diff_hi|f1}}) |
| B to A | Local | Random | {{queue_lockout:direction=BtoA&scenario=S2&order=random/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=random/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S2&order=random/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S2&order=random/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S2&order=random/diff_hi|f1}}) |
| B to A | None | Highest score | {{queue_lockout:direction=BtoA&scenario=S3&order=highest/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=highest/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S3&order=highest/diff_hi|f1}}) |
| B to A | None | Hybrid | {{queue_lockout:direction=BtoA&scenario=S3&order=hybrid/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=hybrid/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=hybrid/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S3&order=hybrid/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S3&order=hybrid/diff_hi|f1}}) |
| B to A | None | Longest wait | {{queue_lockout:direction=BtoA&scenario=S3&order=wait/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=wait/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=wait/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S3&order=wait/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S3&order=wait/diff_hi|f1}}) |
| B to A | None | Random | {{queue_lockout:direction=BtoA&scenario=S3&order=random/lock4|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=random/lock12|f1}} | {{queue_lockout:direction=BtoA&scenario=S3&order=random/diff|f1}} ({{queue_lockout:direction=BtoA&scenario=S3&order=random/diff_lo|f1}} to {{queue_lockout:direction=BtoA&scenario=S3&order=random/diff_hi|f1}}) |

## S6. Data files
All starting rules: `factorial.csv`. Local sample sizes: `local_n.csv`. Other divisions of patients: `seeds.csv`. Queue: `queue.csv`.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Moving a sepsis alert between two hospitals: the threshold needed local re-tuning, the repeat-alert rule did not" as an original research article.

Hospitals adopt alerts tuned elsewhere. Using 40,336 public intensive care records, we moved a complete alert policy between two hospital systems. A budget of 20 alerts per 100 patient-days became {{transfer:AtoB/arms/unchanged/workload|i}} in one direction and {{transfer:BtoA/arms/unchanged/workload|i}} in the other. Resetting the threshold to the local workload, which needs no outcome labels, recovered all that re-tuning the policy could. A simulated review queue showed when the order of review matters.

The study is retrospective, covers two hospital systems and does not measure treatment benefit, as the manuscript states. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
Follows the topics of TRIPOD+AI as far as they apply to a study of alert policies. The official form was not consulted item by item; **complete it before submission**.

| Topic | Where | State |
|---|---|---|
| Data source, setting, eligibility | Methods, Data; Table 1 | Done; dates of care not in the data release |
| Outcome definition | Methods, Data | Done |
| Predictors and missing values | Methods, Models; `01_prepare.py` | Done; boosting handles missing values, logistic regression uses training medians |
| Sample size | Table 1 | All available records; no calculation |
| Patient-level split and external test | Methods | Done |
| Model specification | Methods; code | Done |
| Performance with uncertainty | Results; Supplement | Done |
| Calibration | Discussion | Average only, post hoc |
| Subgroups and fairness | | **Not done**; the release has age and sex only |
| Limitations and intended use | Discussion | Done |
| Protocol, data and code | Statements | Link: author |
