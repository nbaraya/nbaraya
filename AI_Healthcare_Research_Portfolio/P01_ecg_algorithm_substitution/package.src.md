=== README.md
# P01. Same ECG, different decision
Replaces the software that measures an ECG, keeps everything else fixed, and counts how often a frozen prediction model changes its decision.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh` (see `REPRODUCIBILITY_GUIDE.md`)
- **Trace a number:** `NUMERICAL_AUDIT.csv` gives the output file and path behind each computed number in the manuscript.

To change the manuscript, edit `09_Manuscript/manuscript.src.md` and run `python ../shared/build_manuscript.py .` from this folder.
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Structured search; closest eight papers compared, mostly from abstracts |
| Protocol | v1.0 dated before any model was fitted; deviations listed |
| Analysis | Complete |
| Verification | Primary result re-implemented by a separate AI agent; no human verification |
| Manuscript | Drafted |
| Open | Author's own check; full-text reading of the closest papers; ethics, funding and interest statements; public code link; target journal's current rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: PROCEED.**

**Already known.** ECG programs disagree on intervals (Willems 1985; Kligfield 2006, 2014, 2018). Measuring a predictor differently at validation can damage a model's calibration and discrimination (Luijken 2019, 2020). Refitted models can disagree about individuals (Riley 2023).

**Not found.** A study that passes the *same recordings* through different ECG programs and counts changed decisions from a frozen model. PTB-XL+ has been public since 2023, so others may be working on this.

**Defensible contribution.** (1) Paired, per-patient decision change from ECG software alone. (2) A refit benchmark that separates this from ordinary model instability. (3) Evidence that the usual corrections do not help, and why.

**Do not claim.** That measurement heterogeneity is a new idea, that these are the first comparisons of ECG programs, or that the effect is large.

**Search limits.** Structured queries to a bibliographic index, PubMed, arXiv and Crossref on 2026-12-28, screened by title and abstract. Subscription databases (Embase, Web of Science) were not searched. "Not found" is not "does not exist". Repeat the search on the day of submission.

See `01_Literature/comparison_table.csv`.
=== DATA_PROVENANCE.md
# Data provenance
| | PTB-XL | PTB-XL+ |
|---|---|---|
| Version | 1.0.3 | 1.0.1 |
| Source | https://physionet.org/content/ptb-xl/1.0.3/ | https://physionet.org/content/ptb-xl-plus/1.0.1/ |
| Retrieved from | PhysioNet's public AWS mirror, 2026-12-28 | same |
| Licence | CC BY 4.0 | CC BY 4.0 |
| Cite | 10.1038/s41597-020-0495-6 | 10.1038/s41597-023-02153-8 |
| Contents used | Labels, age, sex, patient ID, fold | Features from 12SL, Uni-G and ECGDeli |

ECGs were recorded between October 1989 and June 1996 (dataset paper). Dates in the file are shifted at random for each patient, so they run from 1984 to 2001 and are not real dates. {{results:n/ecg|i}} ECGs from {{results:n/patients|i}} patients were eligible; four of 21,799 lacked Uni-G features.

SHA-256 hashes are in `04_Code/data.sha256`. The four PTB-XL+ files match PhysioNet's published hashes. Raw files are not redistributed here; `04_Code/00_fetch.sh` downloads them.

**Known data issues**
- 12SL omits PR in {{supplementary:pr_zero_or_missing/12sl_missing|p1}}% of ECGs; Uni-G always supplies one.
- P and T amplitude can refer to different phases of a biphasic wave in the two commercial programs.
- The 12SL secondary T-wave amplitudes (`Tp`, `T+`, `T-`) are released in microvolts although other amplitudes are in millivolts. Only the harmonised analysis uses them, after conversion. Consider telling the PTB-XL+ maintainers.
- Uni-G amplitudes above 10 mV occur in ECGs 10565 and 12251, neither in the test fold.
- Labels are cardiologist statements, some made with an automated report in view.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md` before any model was fitted. Internal; not publicly preregistered.

- **Unit:** test-fold ECG; uncertainty resampled by patient.
- **Primary outcome:** share of ECGs whose decision changes when the measurement program changes, minus the share that changes when the model is refitted (20 bootstrap refits). Averaged over five diagnoses and two directions.
- **Interval:** 2,000 patient-cluster bootstrap resamples, percentile method, models held fixed.
- **Smallest excess of interest:** 2 percentage points.
- **Multiplicity:** one primary contrast; everything else is descriptive.
- **Missing values:** left missing for tree models; training-median imputation for logistic regression.
- **Added after results were seen:** harmonised definitions, any-of-five refit comparator, changes by distance from threshold, interval for joint training. Labelled *post hoc* in the paper.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs about 400 MB of disk, internet for the first run, pandoc for the DOCX, and roughly 20 to 40 minutes on four idle cores. Set `PTB_DIR` to reuse downloaded data and `WORK` for temporary files.

| Script | Produces |
|---|---|
| 01_main.py | Fitted models' predictions |
| 02_evaluate.py | results.json, variants.csv, three_algorithms.csv, agreement.csv |
| 04_supplementary.py | supplementary.json |
| 05_, 06_rotation | rotation.csv, rotation_summary.json |
| 07_harmonised.py | harmonised.json |
| 03_figures.py | Figures 1 to 3 |

Independent check: `python 06_Validation/independent_check.py`. Multithreaded tree fitting may change the last digits. `run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. The first attempt failed at the hash check of the download script, which has been corrected.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** A separate AI agent wrote `06_Validation/independent_check.py` from the protocol without using the study code. This is not verification by a second person.

| Quantity | Study | Independent | Agree? |
|---|---|---|---|
| ECGs, patients | 21,795; 18,868 | 21,795; 18,868 | Exact |
| Test ECGs, patients | 2,198; 1,904 | 2,198; 1,904 | Exact |
| Decisions changed by substitution | {{results:primary/substitution/est|p2}}% | 5.62% | Within random-seed variation |
| Decisions changed by refitting | {{results:primary/refit/est|p2}}% | 3.19% | Yes |
| **Excess (95% CI)** | **{{results:primary/excess/est|p2}} ({{results:primary/excess/ci|p2}})** | **2.43 (2.11 to 2.75)** | **Yes** |
| 12SL to ECGDeli changes | {{three_algorithms:model=lgbm&source=12sl&target=ecgdeli/flip|p1}}% | 50.2% | Yes |

**Known-answer checks.** Replacing a program with itself changed 0 decisions. Shuffling measurements between patients changed 39%. Feeding QRS duration in the wrong unit changed 4.1% on its own and 7.2% together with substitution. The method therefore reports zero when it should and reacts to planted errors.

**What the check found, and what was done**
1. Conventional criteria had counted a missing measurement as "not met", inflating disagreement. Fixed; the two implementations now agree.
2. P and T amplitude can describe different phases of a biphasic wave. A harmonised analysis was added: excess {{harmonised:excess/est|p1}} points ({{harmonised:excess/ci|p1}}).
3. The protocol did not state the random seed or bagging frequency. Alternatives gave 5.5 to 5.6%.

**Rotation.** Using each of the ten folds as the test set gave an excess of {{rotation_summary:excess_range|p1}} points.

**Not checked independently:** remedies, group substitutions, distance-from-threshold analysis, harmonised analysis, figures.
Worked examples of changed decisions: `06_Validation/worked_examples.csv`.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain the refit control without notes.
- [ ] Read the full text of Kligfield 2014 and 2018, Luijken 2019 and 2020, Riley 2023, and the PTB-XL+ paper. Only abstracts were read for most of these.
- [ ] Repeat the literature search in Embase or Web of Science with a librarian if possible.
- [ ] Run `sh run_all.sh` on your own computer and compare `05_Results/results.json`.
- [ ] Open three rows of `06_Validation/worked_examples.csv` and find those ECGs in the raw feature files.
- [ ] Trace ten numbers from the manuscript through `NUMERICAL_AUDIT.csv`.
- [ ] Ask an electrophysiologist or ECG expert whether the feature matching is fair to both programs. This is the weakest point in the study.
- [ ] Check every reference against its DOI.
- [ ] Ask WashU's IRB office whether de-identified public data needs a determination, then complete the ethics statement.
- [ ] Complete funding, interests, contributions, ORCID and code link.
- [ ] Decide whether sole authorship is right if an expert contributes substantially.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** If a hospital swaps the software that measures ECGs, does a prediction model built on those measurements still make the same decision for the same tracing?
2. **Why it matters.** Models are validated on average accuracy. A swap could leave the average unchanged and still alter results for individual patients.
3. **What was known.** ECG programs disagree slightly on intervals. Measuring predictors differently can harm a model's calibration.
4. **What is new.** We count changed decisions on identical recordings, and compare that with the changes you would get simply by refitting the model.
5. **Data.** {{results:n/ecg|i}} public ECGs from {{results:n/patients|i}} patients (PTB-XL), measured by GE 12SL, Glasgow Uni-G and ECGDeli (PTB-XL+).
6. **Analyses.** Models for five diagnoses trained on one program and applied, frozen, to the other. Changed decisions, accuracy, calibration and five possible fixes.
7. **Why these.** The same recordings are used twice, so nothing but the software differs. The refit control shows how much change is ordinary model noise.
8. **Findings.** Accuracy barely moved (AUROC {{results:variant_means/lgbm/native/auroc|f3}} to {{results:variant_means/lgbm/substituted/auroc|f3}}), yet {{results:primary/substitution/est|p1}}% of decisions changed, against {{results:primary/refit/est|p1}}% from refitting. Usual fixes did not help much. Matching ECGDeli features by name alone changed half of all decisions.
9. **Main limitations.** One archive from 1989 to 1996. Diagnoses, not outcomes. The excess over refitting is modest, {{results:primary/excess/est|p1}} points, or {{harmonised:excess/est|p1}} under stricter definitions, which is at the smallest size we called meaningful.
10. **What could invalidate it.** If the leftover disagreement comes from mismatched definitions and not measurement, the message changes from "software matters" to "definitions matter".
11. **Independently reproduced.** Cohort, primary result, conventional criteria and the ECGDeli result, by a separate AI agent. No person has reproduced it.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md, above all the feature matching.
13. **Where to submit.** First choice JAMIA; then Computers in Biology and Medicine; then Journal of Electrocardiology. See PUBLICATION_STRATEGY.md.
14. **Fees.** JAMIA is hybrid, so the subscription route should carry no publication charge. The other two could not be confirmed.
15. **Expect these objections.** "Only 2 points." "Old ECGs." "Nobody uses this model." "Raw-waveform AI makes this moot." "PTB-XL labels are not independent of the software." Answers are in `12_Peer_Review/internal_review.md`.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Editor | The excess over refitting is only {{results:primary/excess/est|p1}} points | Major | True and stated in the abstract. The paper argues that accuracy metrics miss the change, not that it is large |
| 2 | ECG expert | The programs define some features differently, so this compares definitions | Major | Harmonised analysis added; the excess falls to {{harmonised:excess/est|p1}} and the text says it no longer clearly exceeds the margin. Residual mismatch possible |
| 3 | Statistician | Intervals ignore model-development uncertainty | Moderate | Stated. The refit control and ten-fold rotation address it in part |
| 4 | Statistician | One refit benchmark is arbitrary | Moderate | Stated as a limitation. A bootstrap refit loses about a third of the unique training cases, so it overstates pure retraining noise and makes our contrast conservative |
| 5 | Clinician | The labels are visible on the ECG; no one deploys this model | Major | Stated as a test case. Extending to an outcome model needs outcome data linked to several ECG programs, which we did not find in public |
| 6 | ML researcher | Raw-waveform models avoid this | Moderate | Acknowledged. Many deployed scores still use derived measurements |
| 7 | Sceptic | Labels were partly informed by automated reports, favouring one program | Moderate | Results shown in both directions; stated as a limitation |
| 8 | Reproducibility | Protocol was not public | Minor | Stated |
| 9 | Editor | Generalisability: one archive, old recordings | Major | Stated. Cannot be fixed with these data |

**Recommendation:** suitable for submission to an informatics journal after the author's checks. Items 2 and 5 are the likeliest reasons for rejection.
=== 10_Supplement/supplement.md
# Supplement

## S1. Software and settings
LightGBM: 400 trees, learning rate 0.03, 15 leaves, at least 50 ECGs per leaf, subsample 0.8, feature fraction 0.5. Logistic regression: L2 penalty, standardised inputs, training-median imputation. No tuning.

## S2. Independent re-analysis
A separate implementation gave an excess of 2.43 percentage points (95% CI 2.11 to 2.75), against {{results:primary/excess/est|p2}} ({{results:primary/excess/ci|p2}}) in the main analysis. Substituting a program for itself changed no decisions; shuffling measurements between patients changed 39%.

## S3. Harmonised definitions
| | Main definition | Harmonised |
|---|---|---|
| Changed by substitution, % | {{results:primary/substitution/est|p1}} ({{results:primary/substitution/ci|p1}}) | {{harmonised:substitution/est|p1}} ({{harmonised:substitution/ci|p1}}) |
| Changed by refitting, % | {{results:primary/refit/est|p1}} ({{results:primary/refit/ci|p1}}) | {{harmonised:refit/est|p1}} ({{harmonised:refit/ci|p1}}) |
| Excess, points | {{results:primary/excess/est|p1}} ({{results:primary/excess/ci|p1}}) | {{harmonised:excess/est|p1}} ({{harmonised:excess/ci|p1}}) |
| AUROC, original | {{results:variant_means/lgbm/native/auroc|f3}} | {{harmonised:auroc_native|f3}} |
| AUROC, replaced | {{results:variant_means/lgbm/substituted/auroc|f3}} | {{harmonised:auroc_sub|f3}} |

Each P and T wave was described in both programs by its largest positive and largest negative phase. P-dependent intervals and axes were removed from both programs when either omitted the PR interval. 12SL secondary T-wave amplitudes are released in microvolts and were converted to millivolts.

## S4. Data files
All results by diagnosis, direction, model and remedy: `variants.csv`. Rotation over ten folds: `rotation.csv`. Agreement for each measurement: `agreement.csv`.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Same electrocardiogram, different decision: replacing the measurement software beneath a frozen prediction model" as an original research article.

Hospitals use different programs to measure ECGs, and many prediction models take those measurements as inputs. Using recordings that were each measured by several programs, we changed only the software and observed what a frozen model did. Accuracy was nearly unchanged (AUROC {{results:variant_means/lgbm/native/auroc|f3}} to {{results:variant_means/lgbm/substituted/auroc|f3}}), but {{results:primary/substitution/est|p1}}% of decisions per diagnosis differed, against {{results:primary/refit/est|p1}}% when the model was only refitted. Recalibration did not resolve this. We believe the paired design, and the case for reporting agreement of decisions alongside accuracy, will interest readers who validate and maintain clinical models.

The effect beyond ordinary model instability is modest, and the manuscript says so. The study uses public, de-identified data. An AI system was used extensively in the analysis and drafting, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests, ethics determination.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# TRIPOD+AI working checklist
Item names are paraphrased. Transfer to the official form (10.1136/bmj-2023-078378) before submission.

| Topic | Where | State |
|---|---|---|
| Title, abstract | Front matter | Done. The title omits "development/validation" because no model is proposed for use |
| Background, objectives | Introduction | Done |
| Health inequalities | Results, subgroups | Partial: age and sex only; ethnicity unavailable |
| Data source, dates, setting | Methods; Limitations | Done |
| Participants, eligibility | Methods, Data | Done |
| Data preparation | Methods; Supplement S3 | Done |
| Outcome | Methods, Data | Done |
| Predictors | Methods, Predictors | Done |
| Sample size | Not justified formally; all eligible data used | Author to accept |
| Missing data | STATISTICAL_ANALYSIS_PLAN.md | Add a sentence if the journal asks |
| Analytical methods, model, thresholds | Methods; Supplement S1 | Done |
| Class imbalance | No correction applied | Done |
| Fairness | Subgroup change rates | Partial |
| Model output, training versus evaluation | Methods | Done |
| Ethics | Statement | Author |
| Funding, interests | Statements | Author |
| Protocol, registration | Methods | Done; not registered |
| Data and code sharing | Statements | Code link: author |
| Patient and public involvement | None | Author to state |
| Participant flow, characteristics | Methods | Partial: add a characteristics table if requested |
| Model specification | Code | Not presented as a usable model |
| Performance with intervals | Results; Table 1 | Partial: intervals for main contrasts |
| Interpretation, limitations | Discussion | Done |
| Usability in current care | Not applicable | |
