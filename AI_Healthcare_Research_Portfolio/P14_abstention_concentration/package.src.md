=== README.md
# P14. Does uncertain AI keep referring the same patients?
Follows patients with repeated ECGs and asks whether uncertainty-based referral falls on the same people more often than chance.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Trace a number:** `NUMERICAL_AUDIT.csv`

To change the manuscript, edit `09_Manuscript/manuscript_template.md` and run `python 04_Code/04_build_manuscript.py`.
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Short search; closest medical paper read in full, others as abstracts |
| Protocol | Dated before any model was fitted to real labels; deviations listed |
| Analysis | Complete |
| Verification | 33 of 33 checks by separately written code from the same AI system; no human verification |
| Manuscript | Drafted |
| Open | Replication in a second archive would matter most; author's own check; author statements; code link |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: MODIFY, then PROCEED.** The question moved from "does referral cluster in patients?" to "how much remains after case mix, is it warranted by error, and can it be avoided safely?"

**Already known.** Uncertainty referral, including in ECG, judged per recording. Uneven abstention between groups. The idea of comparing "failed every time" with chance (Bommasani 2022; Toups 2023; Bommasani 2026). One medical paper reports how many children had frequent abstention, by subgroup (Bilionis 2026).

**Not found.** Per-patient concentration of uncertainty referral measured against chance, broken down by case mix, linked to model error, and tested against patient-aware rules.

**Do not claim.** That clustering is a surprise, or that we invented the measure.

**Search limits.** About 30 queries to web search, OpenAlex, arXiv and PubMed on 2026-12-28. Repeat before submission. See `01_Literature/comparison_table.csv` and `literature_table.csv`.
=== DATA_PROVENANCE.md
# Data provenance
PTB-XL 1.0.3 (10.13026/kfzx-aw45) and PTB-XL+ 1.0.1 from PhysioNet, both CC BY 4.0. Files used: `ptbxl_database.csv`, `scp_statements.csv` and `12sl_features.csv`. Hashes are in `03_Data/raw_sha256.txt`. Raw data and individual predictions are not stored here.

ECGs were recorded from October 1989 to June 1996. Dates in the file are shifted at random for each patient, with intervals preserved.

**Overlap.** P01 uses the same public dataset for a different question. Tell editors if both papers are under review.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `PROTOCOL.md` before models were fitted to real labels. Internal; not publicly preregistered.

- **Unit:** the patient.
- **Primary outcome:** among patients with two or more ECGs, share with every ECG referred, minus the share expected if the same number of ECGs were referred at random, at a 20% referral rate.
- **Interval:** 2,000 patient bootstrap resamples, threshold recalculated each time; models not refitted.
- **Smallest excess of interest:** 3 percentage points.
- **Case mix:** random allocation within progressively finer groups, then a model with all recorded variables.
- **Multiplicity:** one primary contrast; the rest is descriptive.
- **Post hoc items** are listed at the end of `PROTOCOL.md` and labelled in the paper.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Training takes about 40 minutes on one core. Set `P14_RAW` to reuse downloaded data and `P14_TMP` for temporary files.

| Script | Produces |
|---|---|
| 01_train.py | Out-of-fold predictions |
| 02_analyse.py | results.json, estimates.csv, by_recording_count.csv |
| 03_figures_tables.py | Figures 1 to 3 and tables |
| 06_Validation/verify.py | verification.json, verification_log.txt |
| 04_build_manuscript.py | Manuscript and NUMERICAL_AUDIT.csv |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. A first attempt with several processor threads changed the logistic regression sensitivity analysis slightly (for example, excess 4.3 instead of 4.2 points); the command now fixes one thread.
=== VALIDATION_REPORT.md
# P14 validation report (2026-12-28)
`verify.py` was written separately and shares no code with `04_Code`, but by the same AI system. It is not a second human check. It reads the same raw files and the same saved out-of-fold predictions. Full output: `verification_log.txt`, `verification.json`.

**Result: 33/33 checks pass.**

| Area | Route used | Agreement |
|---|---|---|
| Primary observed share | dictionaries, sorting | exact |
| Expected under random referral | 1,000 simulated allocations v analytic formula | 3.15% v 3.15% |
| Primary CI | 400 explicit patient resamples | within 0.11 percentage points at each limit |
| Case mix S1-S4 | 200 permutations within strata v leave-patient-out rates | within 0.13 percentage points |
| Case mix S5 | rebuilt features, different solver | 3.57% v 3.57% |
| Ensemble, conformal scores | recomputed | match |
| Error by referral group, all-wrong share, first-two-ECG pairs, >365-day gap | recomputed | exact |
| Policies A, B, C | own Newton solver, patient-by-patient loop | match |
| Fold 10 retrained, native LightGBM API, new seed | probability correlation 0.995; error 12.3% v 12.2% | pass |
| Known answers | enumeration; random score gives no excess; constant score per patient gives about 20% | pass |
| Broken input | shuffled patient IDs remove excess; reversed score changes result | pass |
| Leakage | no patient in two folds | pass |

**Investigated anomaly.** Policies A and B gave identical net counts (155 patients, 149 errors). This is a coincidence, not a bug: B changed 545 predictions and 64 referrals, and 45 patients changed always-referred status, with changes cancelling. The second program gave the same result.

**Not independently checked:** policy B0, multi-label set size, logistic model, workload figures, subgroups other than the >365-day gap, and out-of-fold predictions for folds 1-9. Tolerances for S3 and S4 were wide (1.2 and 1.5 points) because the two methods differ by design; actual differences were small.

**Development note.** Before real predictions existed, both programs were run on random-number predictions to find bugs. The primary excess was then -0.3 points (10 resamples), as expected under no effect.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and explain the "expected by chance" calculation without notes.
- [ ] Work one example: a patient with two ECGs and a 20% referral rate has about a 4% chance of both being referred.
- [ ] Read Bilionis 2026 and Bommasani 2022 in full.
- [ ] Look at ten always-referred patients' ECGs with a cardiologist. Are they truly borderline? This could add the paper's missing explanation.
- [ ] Rerun `02_analyse.py` and compare `estimates.csv`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Consider replication in MIMIC-IV-ECG or another long-term archive before submission.
- [ ] Check every reference against its DOI or arXiv page. Several are preprints; see whether they have since been published.
- [ ] Ask WashU's IRB office whether de-identified public data needs a determination.
- [ ] Complete funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** When an AI says "I'm not sure" and passes an ECG to a clinician, is it always the same patients?
2. **Why it matters.** A 20% referral rate sounds fair. It is less so if a few patients never get the automated service.
3. **What was known.** Referring uncertain cases improves accuracy on the rest. Groups can be affected unequally.
4. **What is new.** Following individual patients across repeat tests, and comparing with chance.
5. **Data.** 21,799 public ECGs; {{results:data/repeat_patients|i}} patients with at least two.
6. **Analyses.** Refer the least certain 20%. Count patients referred every time. Compare with random referral, then allow for diagnosis and other recorded factors. Test three alternative rules.
7. **Why these.** Chance alone produces some repeat referral, so a raw count would mislead.
8. **Findings.** {{results:estimates/margin|0.2|obs/est|p1}}% were referred every time against {{results:estimates/margin|0.2|exp/est|p1}}% expected. Recorded case mix explained little. These patients had more model errors ({{results:estimates/group|always|error/est|p1}}% against {{results:estimates/group|never|error/est|p1}}% in never-referred patients). A cap of one referral per patient left more errors unseen.
9. **Main limitations.** "Every time" mostly means twice. None of the 171 patients with four or more ECGs was always referred. One archive.
10. **What could invalidate it.** If label errors repeat within patients, some of the error link is an artefact. If a waveform model behaves differently, the size could change.
11. **Independently reproduced.** The primary result and most secondary ones by separate code from the same AI. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** First JAMIA or Artificial Intelligence in Medicine; then International Journal of Medical Informatics; PLOS Digital Health or JAMIA Open if fees are acceptable. See PUBLICATION_STRATEGY.md.
14. **Fees.** JAMIA is hybrid. PLOS Digital Health and JAMIA Open are fully open access and charge.
15. **Expect these objections.** "Of course uncertainty is correlated within a patient." "Twice is not repeatedly." "Your cap was bound to fail." Answers are in `12_Peer_Review/internal_review.md`.
=== 10_Supplement/supplement.md
# Supplement

## S1. Case mix
How the expected share changes as referral is randomised within finer groups: `08_Tables/tableS1_decomposition.csv`.

## S2. Subgroups
`08_Tables/tableS2_subgroups.csv`. Differences between subgroups were not tested.

## S3. First two ECGs
`08_Tables/tableS3_pairs.csv`.

## S4. Referral rates
| Referral rate | Observed, % | Expected, % | Excess, points (95% CI) |
|---|---|---|---|
| 5% | {{results:estimates/margin|0.05|obs/est|p1}} | {{results:estimates/margin|0.05|exp/est|p1}} | {{results:estimates/margin|0.05|excess/est|p1}} ({{results:estimates/margin|0.05|excess/lo|p1}} to {{results:estimates/margin|0.05|excess/hi|p1}}) |
| 10% | {{results:estimates/margin|0.1|obs/est|p1}} | {{results:estimates/margin|0.1|exp/est|p1}} | {{results:estimates/margin|0.1|excess/est|p1}} ({{results:estimates/margin|0.1|excess/lo|p1}} to {{results:estimates/margin|0.1|excess/hi|p1}}) |
| 20% (primary) | {{results:estimates/margin|0.2|obs/est|p1}} | {{results:estimates/margin|0.2|exp/est|p1}} | {{results:estimates/margin|0.2|excess/est|p1}} ({{results:estimates/margin|0.2|excess/lo|p1}} to {{results:estimates/margin|0.2|excess/hi|p1}}) |
| 30% | {{results:estimates/margin|0.3|obs/est|p1}} | {{results:estimates/margin|0.3|exp/est|p1}} | {{results:estimates/margin|0.3|excess/est|p1}} ({{results:estimates/margin|0.3|excess/lo|p1}} to {{results:estimates/margin|0.3|excess/hi|p1}}) |
| 40% | {{results:estimates/margin|0.4|obs/est|p1}} | {{results:estimates/margin|0.4|exp/est|p1}} | {{results:estimates/margin|0.4|excess/est|p1}} ({{results:estimates/margin|0.4|excess/lo|p1}} to {{results:estimates/margin|0.4|excess/hi|p1}}) |
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Do uncertain medical AI systems keep referring the same patients?" as an original research article.

Referring uncertain cases to a clinician is a common proposal for safer medical AI, and it is judged one test at a time. We followed {{results:data/repeat_patients|i}} patients with repeated ECGs. When the least certain 20% of recordings were referred, {{results:estimates/margin|0.2|obs/est|p1}}% of patients were referred every time, against {{results:estimates/margin|0.2|exp/est|p1}}% expected by chance. Recorded case mix explained little of the difference. Limiting referrals per patient, the obvious remedy, left more errors unreferred.

Most of these patients had only two recordings and the data come from one archive, as the manuscript states. The data are public and de-identified. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, related manuscript using the same public dataset, competing interests, ethics determination.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# TRIPOD+AI working checklist
Item names are paraphrased. Transfer to the official form (10.1136/bmj-2023-078378) before submission.

| Topic | Where | State |
|---|---|---|
| Title, abstract | Front matter | Done; an audit of a referral policy, not a model proposed for use |
| Background, objectives | Introduction | Done |
| Data source, dates, setting | Methods, Data | Done |
| Participants and flow | Methods, Data | Done |
| Outcome and predictors | Methods | Done |
| Missing data | Handled by the tree model | Add a sentence if asked |
| Model and settings | Methods; code | Done |
| Separation of patients in training and testing | Methods | Done |
| Fairness | Results, sex and age | Partial; ethnicity unavailable |
| Performance with intervals | Results, tables | Done for main results |
| Limitations and interpretation | Discussion | Done |
| Protocol and registration | Methods | Done; not registered |
| Ethics, funding, interests | Statements | Author |
| Data and code sharing | Statement | Code link: author |
| Patient and public involvement | None | Author to state |
