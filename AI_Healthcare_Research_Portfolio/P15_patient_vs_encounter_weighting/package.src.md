=== README.md
# P15. Equal patient weighting, repeat flags and the unit of evaluation in readmission prediction
Tests whether weighting patients equally in training finds more distinct readmitted patients than ordinary encounter weighting when the number of flags is fixed, and compares that with limiting repeat flags.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Reuse:** `04_Code/common.py` (weights, random-intercept model, flagging policies)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Web, PubMed, Crossref and arXiv searches; closest papers compared, mostly from abstracts or automated page summaries |
| Protocol | v1.0 committed and pushed before any evaluation patient was scored; addendum lists six post hoc analyses |
| Analysis | Complete |
| Verification | Main results recomputed by separately written code from the same AI system; no human verification |
| Manuscript | Drafted |
| Open | Author's own check, author statements, ethics determination, public code link, target journal's rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: PROCEED, modified, as a short paper of modest novelty.** The training-weight question alone would not justify a paper.

**Already known.** Inverse-cluster-size weighting and within-cluster resampling (Hoffman 2001, Williamson 2003). Resampling one visit per person did not help suicide risk prediction (Coley 2021). First, all, GEE and cluster-weighted GEE models for readmission in diabetes, scored per discharge (Zhao 2020). One-admission models lose accuracy on all admissions (van Walraven 2013). Results differ by unit of evaluation (Tuttle 2026, Edelson 2024).

**Not found.** A study that fixes the number of flags, counts distinct patients found, and separates training weights from the repeat-flag rule and from the unit of evaluation.

**Defensible contribution.** (1) A null for training weights with a preset margin, on a patient-level outcome. (2) A larger effect of the repeat-flag rule, with its price. (3) A simulation showing when weighting helps, and that it then needs the matching flag rule.

**Against.** Old and heavily used dataset; the policy result depends on an undocumented encounter order; the null repeats Coley 2021 in spirit. **Fallback:** if the author or a reviewer finds this too thin, fold the policy result into the alert-capacity paper (P12) or the abstention-concentration paper (P14).

**Search limits.** English, one day, automated; several Crossref queries failed and were not all repeated. Absence of a hit is not proof of absence.
=== DATA_PROVENANCE.md
# Data provenance
| | |
|---|---|
| Source | Diabetes 130-US hospitals for years 1999-2008, UCI Machine Learning Repository, dataset 296 |
| Obtained from | https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip. The archive was already on the machine when this study began; `00_download.py` checks a fresh copy against the hash below |
| SHA-256 of archive | f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a |
| Licence | CC BY 4.0 |
| Cite | 10.1155/2014/781670 |
| Size | {{cohort:all_encounters|i}} encounters, {{cohort:all_patients|i}} patients |
| Privacy | De-identified, public. No raw data are stored in this folder |

**Rules applied.** Excluded: discharge codes 11, 13, 14, 19, 20, 21 (death, hospice), {{cohort:excluded_encounters|i}} encounters. Development sample: {{cohort:dev_patients|i}} patients, removed. "None" in the laboratory columns means "not measured" and was kept as a category. Weight and payer code were not used.

**Encounter order.** No dates exist. Order by identifier fits age, prior-year counts and readmission labels, but {{cohort:order/age_falls|i}} age reversals and {{cohort:order/death_not_last|i}} deaths that are not last show it is not perfect.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly preregistered.

- **Unit:** patient for the primary outcome.
- **Primary outcome:** proportion of patients with a positive encounter who are flagged on a positive encounter, flags for 10% of test encounters, repeated flags allowed.
- **Primary contrast:** equal-patient minus encounter weighting, logistic regression.
- **Margin:** 1 percentage point either way.
- **Interval:** 1,000 bootstrap samples of patients, thresholds recomputed, models fixed, averaged over 10 repeats of 5-fold cross-validation. Post hoc: 60 samples with refitting.
- **Key secondary:** one-flag minus repeated-flag policy; equal minus encounter weighting under one flag.
- **Multiplicity:** one primary contrast; no correction elsewhere.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs pandoc, internet access and about 3 GB of memory. Set `WORK` to choose the working folder.

| Script | Produces |
|---|---|
| 00_download.py | Raw data, hash check |
| 01_score.py | Out-of-fold scores; `cohort.json`, `random_intercept.json` |
| 02_evaluate.py | `yield.csv`, `primary.json`, `models.csv`, `reference.json` |
| 03_simulation.py | `simulation.json` |
| 04_posthoc.py, 04b_extra.py | `posthoc.json`, `extra.json` |
| 05_figures.py | Figures 1 to 3 |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. Finished parts are skipped on a rerun; delete the working folder to start afresh.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study, with a separately written program. This is not verification by a second person, nor by a separate agent.

| Check | Result |
|---|---|
| Cohort rebuilt from the raw file with plain loops | {{validation:cohort/encounters|i}} encounters, {{validation:cohort/patients|i}} patients, {{validation:cohort/positive_patients|i}} readmitted patients: same |
| Patients found, recomputed from saved scores (2 models, 2 weights, 2 policies, 10 repeats) | Largest difference {{validation:rescored_max_abs_difference|f6}} |
| Models refitted with a separate design matrix and solver, repeat 1 | Encounter {{validation:refit/encounter_0/refit/all|p1}}%, equal {{validation:refit/equal_0/refit/all|p1}}% (study: {{validation:refit/encounter_0/study/all|p1}}%, {{validation:refit/equal_0/study/all|p1}}%) |
| Same, repeat 2 | {{validation:refit/encounter_1/refit/all|p1}}%, {{validation:refit/equal_1/refit/all|p1}}% (study: {{validation:refit/encounter_1/study/all|p1}}%, {{validation:refit/equal_1/study/all|p1}}%) |
| Same, one-flag policy, repeat 1, encounter weights | {{validation:refit/encounter_0/refit/first|p1}}% (study {{validation:refit/encounter_0/study/first|p1}}%) |
| Hand-made cases for policies and weights | All pass |
| Null: random scores | {{validation:null_random_scores/found|p1}}% found; theory {{validation:null_random_scores/expected|p1}}% |
| Upper limit: near-perfect scores | {{validation:perfect_scores/found_all|p1}}% (repeated flags), {{validation:perfect_scores/found_first|p1}}% (one flag) |
| Broken on purpose: total number of encounters, which includes the future, used as the score | {{validation:broken_total_encounters_as_score/found_all|p1}}% and {{validation:broken_total_encounters_as_score/found_first|p1}}%: under one flag it beats every honest model, which shows why it must never be a predictor |
| Random-intercept model on simulated data, true standard deviation 1 | {{validation:random_intercept_recovery/sd|f2}} |
| Identities shuffled, full refit | Equal minus encounter {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p2}} points ({{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p2}} to {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p2}}) |

**Why the refit differs by up to 0.4 points.** The separate program grouped rare categories differently. The contrast between weights stayed near zero and the one-flag gain was of similar size.

**Shared pieces.** The check used the study's saved scores (for rescoring), its random seeds for the split, and its exclusion rule.

**Not checked independently:** bootstrap intervals (only tested against the plain counting code), gradient boosting fits, AUROC and calibration, post hoc analyses, figures. In simulation S1 the fitted patient standard deviation was {{simulation:S1/random_intercept_sd_fitted/mean|f2}} against a true {{simulation:S1/random_intercept_sd_fitted/truth|f1}}; some bias is expected when the number of encounters depends on risk.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain training weight, flagging policy and unit of evaluation without notes.
- [ ] Decide whether the paper is worth submitting alone or should be folded into P12 or P14 (see NOVELTY_ASSESSMENT.md).
- [ ] As a clinician: is one flag per patient, or one per period, how follow-up programmes work where you train?
- [ ] Is 1 percentage point a sensible margin? It was chosen by the AI system.
- [ ] Judge whether the evidence for encounter order is good enough for the policy result.
- [ ] Read Coley 2021, Zhao 2020, van Walraven 2013 and Minayi 2026 in full.
- [ ] Sort the raw file by patient and encounter ID and look at ten patients with several encounters.
- [ ] Rerun at least `02_evaluate.py` and `06_Validation/independent_check.py`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI.
- [ ] Obtain an institutional determination on human-subjects review.
- [ ] Complete funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** Readmission models learn from admissions, and some patients have many. If every patient counted the same in training, would we find more different patients who come back?
2. **Why it matters.** Follow-up teams can reach only so many people.
3. **What was known.** Similar weighting did not help in suicide prediction. Nobody we found had counted distinct patients under a fixed number of flags.
4. **What is new.** We separated three things: weights in training, rules for repeat flags, and whether results are counted per admission or per patient.
5. **Data.** {{cohort:encounters|i}} public hospital encounters of {{cohort:patients|i}} patients with diabetes, 1999 to 2008.
6. **Analyses.** Eight ways of training, flags for 10% of discharges, with and without a limit of one flag per patient. A shuffled-identity control and simulations.
7. **Why these.** They show whether an effect is real and when weighting could help.
8. **Findings.** Equal weighting: {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/est|p1}}% of readmitted patients found against {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}}%; no important difference. One flag per patient: {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/est|p1}}%, but fewer flags were right and frequent attenders lost out.
9. **Main limitations.** Old data, no dates, no test of whether flags help.
10. **What could invalidate it.** If encounter numbers are not in time order, the one-flag gain is not real; it vanished when we shuffled the order. The weighting result does not depend on order.
11. **Independently reproduced.** The main results, by a second program from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggested order: Journal of Biomedical Informatics (ambitious); International Journal of Medical Informatics (realistic); Applied Clinical Informatics (fallback). BMC Medical Research Methodology also fits but charges every author.
14. **Fees.** Applied Clinical Informatics is hybrid, so open access and its fee are optional. The two Elsevier journals are not in the Directory of Open Access Journals, so a route without a fee probably exists, but this was not confirmed.
15. **Expect these objections.** "Known theory." "Old dataset." "Order is assumed." Answers are in `12_Peer_Review/internal_review.md`.
=== PUBLICATION_STRATEGY.md
# Publication strategy
Candidate journals: Journal of Biomedical Informatics, International Journal of Medical Informatics, Applied Clinical Informatics. Only the last journal's fee model was confirmed on its own site; word limits were not checked for any.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Methods | The theory is known and Coley 2021 already found no gain | Major | Agreed and cited. The addition is the patient-level outcome at a fixed budget and the comparison with flagging policy |
| 2 | Data scientist | The one-flag gain rests on an undocumented order | Major | **Not resolved.** Shuffling removes the gain; stated in abstract, Results and Discussion |
| 3 | Statistician | Intervals ignore refitting | Major | Post hoc refitting gives {{posthoc:refit/primary/ci|p1}} points, still inside the margin |
| 4 | Statistician | The margin is arbitrary | Moderate | Set before results, with its meaning in patients; author must agree |
| 5 | Clinician | One flag for ever is unrealistic | Major | Agreed; no dates, so no time-limited rule could be tested. Limits of two and three flags shown |
| 6 | Clinician | Frequent attenders are those who need help most | Major | The loss in this group is reported as a cost, and no policy is recommended |
| 7 | Statistician | 1/n uses later encounters | Moderate | Only in training weights, never in scoring; its effect on calibration is reported |
| 8 | Data scientist | The random-intercept model ignores a patient's earlier outcomes | Moderate | True. Updating the patient effect from earlier encounters would need trustworthy dates. Prior-year counts carry part of this |
| 9 | Methods | S2 was tuned until weighting helped | Moderate | Disclosed in protocol and Methods; it is a control showing that a benefit can be detected |
| 10 | Statistician | "Readmitted patients count once" did beat the reference | Moderate | Reported; exploratory, lowers AUROC and calibration, and adds nothing under one flag |
| 11 | Editor | Many comparisons | Moderate | One primary contrast; the rest labelled secondary, exploratory or post hoc |
| 12 | Ethics | No analysis by race or sex | Moderate | **Not done.** Outside the protocol; should be considered before any use |

**Recommendation:** a sound but modest paper. Repeating the policy analysis in dated records (for example MIMIC-IV, which needs credentialed access) would strengthen it most.
=== 10_Supplement/supplement.md
# Supplement

## S1. All ways of training, both models
Readmitted patients found, %, flags for 10% of encounters, with the difference from encounter weighting in percentage points (95% CI).

| Model | Training | Repeated flags | Difference | One flag | Difference |
|---|---|---|---|---|---|
| Logistic | Encounter | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found/est|p1}} | reference | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/est|p1}} | reference |
| Logistic | Equal | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | Capped at 2 | {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=cap2&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=cap2&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=cap2&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=cap2&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=cap2&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | One random encounter | {{yield:config=main&learner=logit&arm=one_random&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=one_random&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=one_random&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=one_random&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=one_random&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=one_random&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=one_random&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=one_random&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | Average of 20 such models | {{yield:config=main&learner=logit&arm=resample20&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=resample20&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=resample20&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=resample20&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=resample20&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=resample20&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=resample20&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=resample20&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | Random intercept | {{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=random_intercept&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=random_intercept&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=random_intercept&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=random_intercept&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=random_intercept&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | First encounter only | {{yield:config=main&learner=logit&arm=first&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=first&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=first&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=first&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=first&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=first&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=first&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=first&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Logistic | Readmitted patients once (exploratory) | {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Boosting | Encounter | {{yield:config=main&learner=boost&arm=encounter&policy=all&budget=10&metric=found/est|p1}} | reference | {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=10&metric=found/est|p1}} | reference |
| Boosting | Equal | {{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Boosting | Capped at 2 | {{yield:config=main&learner=boost&arm=cap2&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=cap2&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=cap2&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=cap2&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=cap2&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=cap2&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=cap2&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=cap2&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Boosting | One random encounter | {{yield:config=main&learner=boost&arm=one_random&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=one_random&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=one_random&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=one_random&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=one_random&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=one_random&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=one_random&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=one_random&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Boosting | First encounter only | {{yield:config=main&learner=boost&arm=first&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=first&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=first&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=first&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=first&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=first&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=first&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=first&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |
| Boosting | Readmitted patients once (exploratory) | {{yield:config=main&learner=boost&arm=positive_once&policy=all&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=positive_once&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=positive_once&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=positive_once&policy=first&budget=10&metric=found/est|p1}} | {{yield:config=main&learner=boost&arm=positive_once&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=positive_once&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) |

## S2. Sensitivity analyses
Equal minus encounter weighting, and one-flag minus repeated-flag policy with encounter weights; percentage points (95% CI).

| Analysis | Equal minus encounter, repeated flags | Equal minus encounter, one flag | One flag minus repeated flags |
|---|---|---|---|
| Main, logistic | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Main, boosting | {{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=main&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Budget 5%, logistic | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=5&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=5&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=5&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=5&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=5&metric=found/diff_all|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=5&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=5&metric=found/diff_all_hi|p1}}) |
| Budget 20%, logistic | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=20&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=20&metric=found/diff_enc|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=20&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=20&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=20&metric=found/diff_all|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=20&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=20&metric=found/diff_all_hi|p1}}) |
| Budget 5%, boosting | {{yield:config=main&learner=boost&arm=equal&policy=all&budget=5&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=all&budget=5&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=all&budget=5&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=equal&policy=first&budget=5&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=first&budget=5&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=first&budget=5&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=5&metric=found/diff_all|p1}} ({{yield:config=main&learner=boost&arm=encounter&policy=first&budget=5&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=5&metric=found/diff_all_hi|p1}}) |
| Budget 20%, boosting | {{yield:config=main&learner=boost&arm=equal&policy=all&budget=20&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=all&budget=20&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=all&budget=20&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=equal&policy=first&budget=20&metric=found/diff_enc|p1}} ({{yield:config=main&learner=boost&arm=equal&policy=first&budget=20&metric=found/diff_enc_lo|p1}} to {{yield:config=main&learner=boost&arm=equal&policy=first&budget=20&metric=found/diff_enc_hi|p1}}) | {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=20&metric=found/diff_all|p1}} ({{yield:config=main&learner=boost&arm=encounter&policy=first&budget=20&metric=found/diff_all_lo|p1}} to {{yield:config=main&learner=boost&arm=encounter&policy=first&budget=20&metric=found/diff_all_hi|p1}}) |
| No prior-year counts, logistic | {{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=nohist&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=nohist&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=nohist&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=nohist&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=nohist&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| No prior-year counts, boosting | {{yield:config=nohist&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=nohist&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=nohist&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=nohist&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=nohist&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=nohist&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=nohist&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=nohist&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=nohist&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Death and hospice kept, logistic | {{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=keepdeath&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=keepdeath&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=keepdeath&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=keepdeath&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=keepdeath&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=keepdeath&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=keepdeath&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Identities shuffled, logistic (negative control) | {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=shuffled&learner=logit&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=shuffled&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=shuffled&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=shuffled&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=shuffled&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Identities shuffled, boosting (negative control) | {{yield:config=shuffled&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc|p1}} ({{yield:config=shuffled&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=shuffled&learner=boost&arm=equal&policy=all&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=shuffled&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=shuffled&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=shuffled&learner=boost&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=shuffled&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=shuffled&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=shuffled&learner=boost&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |
| Encounter order shuffled within patients | not affected | {{yield:config=randorder&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc|p1}} ({{yield:config=randorder&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_lo|p1}} to {{yield:config=randorder&learner=logit&arm=equal&policy=first&budget=10&metric=found/diff_enc_hi|p1}}) | {{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all|p1}} ({{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_lo|p1}} to {{yield:config=randorder&learner=logit&arm=encounter&policy=first&budget=10&metric=found/diff_all_hi|p1}}) |

## S3. Results by number of encounters, logistic regression
Readmitted patients found, % (95% CI).

| Encounters | Encounter weights, repeated flags | Equal weights, repeated flags | Encounter weights, one flag | Equal weights, one flag |
|---|---|---|---|---|
| 1 | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n1/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n1/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n1/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n1/hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n1/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n1/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n1/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n1/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n1/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n1/hi|p1}}) |
| 2 | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n2/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n2/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n2/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n2/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n2/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n2/hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n2/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n2/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n2/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n2/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n2/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n2/hi|p1}}) |
| 3 to 4 | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n3_4/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n3_4/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n3_4/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n3_4/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n3_4/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n3_4/hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n3_4/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n3_4/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n3_4/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n3_4/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n3_4/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n3_4/hi|p1}}) |
| 5 or more | {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=all&budget=10&metric=found_n5plus/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=all&budget=10&metric=found_n5plus/hi|p1}}) | {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n5plus/est|p1}} ({{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n5plus/lo|p1}} to {{yield:config=main&learner=logit&arm=encounter&policy=first&budget=10&metric=found_n5plus/hi|p1}}) | {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n5plus/est|p1}} ({{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n5plus/lo|p1}} to {{yield:config=main&learner=logit&arm=equal&policy=first&budget=10&metric=found_n5plus/hi|p1}}) |

## S4. Observed divided by expected readmissions by number of encounters
Repeats of cross-validation averaged; no intervals.

| Model | Training | 1 | 2 | 3 to 4 | 5 or more | All |
|---|---|---|---|---|---|---|
| Logistic | Encounter | {{models:config=main&learner=logit&arm=encounter/oe_n1|f2}} | {{models:config=main&learner=logit&arm=encounter/oe_n2|f2}} | {{models:config=main&learner=logit&arm=encounter/oe_n3_4|f2}} | {{models:config=main&learner=logit&arm=encounter/oe_n5plus|f2}} | {{models:config=main&learner=logit&arm=encounter/oe_enc|f2}} |
| Logistic | Equal | {{models:config=main&learner=logit&arm=equal/oe_n1|f2}} | {{models:config=main&learner=logit&arm=equal/oe_n2|f2}} | {{models:config=main&learner=logit&arm=equal/oe_n3_4|f2}} | {{models:config=main&learner=logit&arm=equal/oe_n5plus|f2}} | {{models:config=main&learner=logit&arm=equal/oe_enc|f2}} |
| Boosting | Encounter | {{models:config=main&learner=boost&arm=encounter/oe_n1|f2}} | {{models:config=main&learner=boost&arm=encounter/oe_n2|f2}} | {{models:config=main&learner=boost&arm=encounter/oe_n3_4|f2}} | {{models:config=main&learner=boost&arm=encounter/oe_n5plus|f2}} | {{models:config=main&learner=boost&arm=encounter/oe_enc|f2}} |
| Boosting | Equal | {{models:config=main&learner=boost&arm=equal/oe_n1|f2}} | {{models:config=main&learner=boost&arm=equal/oe_n2|f2}} | {{models:config=main&learner=boost&arm=equal/oe_n3_4|f2}} | {{models:config=main&learner=boost&arm=equal/oe_n5plus|f2}} | {{models:config=main&learner=boost&arm=equal/oe_enc|f2}} |

## S5. One flag at the highest-scoring encounter (needs hindsight)
Flagging each patient's highest-scoring encounter found {{yield:config=main&learner=logit&arm=encounter&policy=best&budget=10&metric=found/est|p1}}% of readmitted patients, less than either usable policy, because the highest score is often at the last recorded encounter, which is rarely followed by a readmission.

## S6. Refitted bootstrap (*post hoc*, {{posthoc:refit/refits|i}} samples)
| Contrast | Points | Interval, models fixed | Interval with refitting |
|---|---|---|---|
| Equal minus encounter, repeated flags | {{primary:primary/est|p2}} | {{primary:primary/ci|p2}} | {{posthoc:refit/primary/ci|p2}} |
| One flag minus repeated flags | {{primary:policy/est|p2}} | {{primary:policy/ci|p2}} | {{posthoc:refit/policy/ci|p2}} |
| Equal minus encounter, one flag | {{primary:equal_under_first/est|p2}} | {{primary:equal_under_first/ci|p2}} | {{posthoc:refit/equal_under_first/ci|p2}} |

Refitted intervals are the estimate plus or minus 1.96 bootstrap standard deviations.

## S7. Simulation
Predictors x1 to x3 are standard normal. The patient's hidden effect u is standard normal and adds 0.8u to the log-odds in S1 to S3. S0 and S1: both x1 and x2 have coefficient 0.7. S2 and S3: x1 (coefficient 1) matters only in frequent attenders and x2 only in others. The intercept is −2.6. Training and test sets have 12,000 patients each. An earlier version of S2 did not favour equal weighting and was changed before the protocol was written.

| Scenario | Policy | Encounter, % | Equal, % | Difference (95% interval of the mean) |
|---|---|---|---|---|
| S0 | Repeated flags | {{simulation:S0/all/encounter/found|p1}} | {{simulation:S0/all/equal/found|p1}} | {{simulation:S0/all/equal/diff|p2}} ({{simulation:S0/all/equal/mc_ci|p2}}) |
| S0 | One flag | {{simulation:S0/first/encounter/found|p1}} | {{simulation:S0/first/equal/found|p1}} | {{simulation:S0/first/equal/diff|p2}} ({{simulation:S0/first/equal/mc_ci|p2}}) |
| S1 | Repeated flags | {{simulation:S1/all/encounter/found|p1}} | {{simulation:S1/all/equal/found|p1}} | {{simulation:S1/all/equal/diff|p2}} ({{simulation:S1/all/equal/mc_ci|p2}}) |
| S1 | One flag | {{simulation:S1/first/encounter/found|p1}} | {{simulation:S1/first/equal/found|p1}} | {{simulation:S1/first/equal/diff|p2}} ({{simulation:S1/first/equal/mc_ci|p2}}) |
| S2 | Repeated flags | {{simulation:S2/all/encounter/found|p1}} | {{simulation:S2/all/equal/found|p1}} | {{simulation:S2/all/equal/diff|p2}} ({{simulation:S2/all/equal/mc_ci|p2}}) |
| S2 | One flag | {{simulation:S2/first/encounter/found|p1}} | {{simulation:S2/first/equal/found|p1}} | {{simulation:S2/first/equal/diff|p2}} ({{simulation:S2/first/equal/mc_ci|p2}}) |
| S3 | Repeated flags | {{simulation:S3/all/encounter/found|p1}} | {{simulation:S3/all/equal/found|p1}} | {{simulation:S3/all/equal/diff|p2}} ({{simulation:S3/all/equal/mc_ci|p2}}) |
| S3 | One flag | {{simulation:S3/first/encounter/found|p1}} | {{simulation:S3/first/equal/found|p1}} | {{simulation:S3/first/equal/diff|p2}} ({{simulation:S3/first/equal/mc_ci|p2}}) |

Predicted risk under equal weighting was {{simulation:S0/equal_predicted_over_observed|f2}} of the observed rate in S0 and {{simulation:S1/equal_predicted_over_observed|f2}} in S1.
## S8. Patient-averaged sensitivity and calibration slope, logistic regression
Patient-averaged sensitivity is the mean, over readmitted patients, of the proportion of their positive encounters that were flagged. No intervals were computed.

| Training | Patient-averaged sensitivity, repeated flags, % | One flag, % | Slope per encounter | Slope per patient |
|---|---|---|---|---|
| Encounter | {{extra:patient_averaged_sensitivity/encounter_all|p1}} | {{extra:patient_averaged_sensitivity/encounter_first|p1}} | {{models:config=main&learner=logit&arm=encounter/slope_enc|f2}} | {{models:config=main&learner=logit&arm=encounter/slope_pat|f2}} |
| Equal | {{extra:patient_averaged_sensitivity/equal_all|p1}} | {{extra:patient_averaged_sensitivity/equal_first|p1}} | {{models:config=main&learner=logit&arm=equal/slope_enc|f2}} | {{models:config=main&learner=logit&arm=equal/slope_pat|f2}} |
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Equal patient weighting in training did not find more readmitted patients under a fixed flagging budget; limiting repeat flags did, at a cost" as an original research article.

Models that choose patients for follow-up are trained on encounters, and frequently admitted patients supply many. In {{cohort:encounters|i}} public hospital encounters we compared training weights, rules for repeat flags and units of evaluation while holding the number of flags fixed. Equal patient weighting changed the proportion of readmitted patients found by {{primary:primary/est|p1}} percentage points ({{primary:primary/ci|p1}}), within a margin set beforehand. One flag per patient found {{primary:policy/est|p1}} points more, with fewer correct flags and at the expense of the most often admitted.

The data are old and undated, and the policy result depends on the order of encounter identifiers, as the manuscript states. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
Follows the topics of TRIPOD+AI as far as they apply to a comparison of training and flagging methods. The official form was not consulted item by item; **complete it before submission**.

| Topic | Where | State |
|---|---|---|
| Data source, setting, eligibility | Methods, Data; Table 1 | Done |
| Outcome definition | Methods, Data | Done, as recorded in the dataset |
| Predictors and missing values | Methods; `common.py` | Done; missing categories kept as a level |
| Sample size | Table 1 | All available records; no calculation |
| Patient-level split | Methods, Analysis | Done |
| External validation | | **Not done** |
| Model specification | Methods; code | Done; coefficients not reported because no model is proposed for use |
| Performance with uncertainty | Results; Supplement | Done; AUROC and calibration without intervals |
| Subgroups and fairness | | **Not done** for race and sex |
| Limitations and intended use | Discussion | Done |
| Protocol, data and code | Statements | Link: author |
