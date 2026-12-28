=== README.md
# P20. Rebuilding treatment effects from ClinicalTrials.gov results
Applies fixed rules to posted results of two-arm randomized trials, calculates the crude effect, and compares it with the sponsor's own estimate.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Your main task:** `06_Validation/BLINDED_REVIEW_INSTRUCTIONS.md` and `06_Validation/blinded_form.csv`. Do not open the key first.
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Reuse:** `04_Code/rules.py` (frozen rules)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Structured PubMed and web searches; closest papers compared, mostly from abstracts |
| Protocol | v1.0 before the evaluation run, with hashes of the frozen code; one post hoc addendum |
| Analysis | Complete |
| Verification | Second program by the same AI system; 33 constructed cases; AI reading of samples. **No human verification** |
| Manuscript | Drafted |
| Open | Hand check of 60 trials, author statements, public code link, target journal's current rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: MODIFY, then PROCEED.** The original idea, testing language-model extraction, is already covered by several papers from 2024 to 2026. The question was changed to what fixed rules can recover from the registry's structured fields.

**Already known.** Registry results can be exported and used in meta-analysis (Pradhan 2019). Registry and publication often differ (Hartung 2014). Data extraction errors are common, including wrong signs (Gøtzsche 2007; Mathes 2017; Huang 2026).

**Not found.** A study that calculates effects from registry fields for all eligible trials by prespecified rules and compares them with the estimate in the same record, or that measures how often posted estimates run in the opposite direction.

**Defensible contribution.** (1) The share of trials that need no human judgement. (2) Internal agreement of the record. (3) The frequency and size of direction and denominator errors. (4) Reusable, frozen rules.

**Do not claim.** First automatic extraction from ClinicalTrials.gov, or any accuracy against the truth.

**Search limits.** PubMed and general web search on 2026-12-28, not a systematic review. Embase, Scopus, theses and software documentation were not searched. Most papers were read as abstracts only.
=== DATA_PROVENANCE.md
# Data provenance
| | |
|---|---|
| Source | ClinicalTrials.gov API v2, https://clinicaltrials.gov/api/v2/studies |
| Version | API 2.0.5; data timestamp 2026-12-22T10:00:05 |
| Retrieved | 2026-12-28, no key, generic client name |
| Filter | Interventional, completed, has results, randomized, parallel assignment |
| Records | {{flow:records|i}}; {{flow:two_arm|i}} with exactly two arms |
| Split | SHA-256 of "P20" + trial number, mod 100, below 15 = development ({{flow:development_two_arm|i}}); rest = evaluation ({{flow:evaluation_two_arm|i}}) |
| Hashes | `03_Data/snapshot_manifest.json`, one SHA-256 per page |
| Privacy | Aggregate public results; no participant data |

The raw pages (118 MB compressed) are not in this folder, and the registry changes daily, so they cannot be downloaded again unchanged. The evaluation set taken from them (20,446 trials with exactly two arms) is kept as `03_Data/evaluation_snapshot_2026-12-22.jsonl.xz` (37 MB, in the repository but not in the ZIP; SHA-256 `c5e2bd20b00189fc2ecaa04b2f0be2e7ad334a3a2ee78d8c271a0316fa02e9c9`). To rerun the evaluation: unpack it, save it as `evaluation.jsonl.gz` in the work folder, and start at the evaluation step of `run_all.sh`. The development set (3,644 trials) and the independent program's page-level input are not kept.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `PROTOCOL.md` before the evaluation run. Internal; not publicly preregistered.

- **Unit:** the trial, first listed primary outcome.
- **Primary quantity:** proportion of eligible evaluation trials with a 2×2 table and an identified comparator.
- **Interval:** Wilson 95%; also a bootstrap of registering organizations.
- **Main secondary quantity:** exact agreement, within posted rounding and in the same direction, with a posted estimate not described as adjusted.
- **Not compared:** time-to-event estimates. Model-based and adjusted estimates are shown separately and not counted as errors.
- **Multiplicity:** one primary quantity; everything else is descriptive, with no hypothesis tests.
- **Post hoc analyses:** listed in Addendum 1 of the protocol.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Set `WORK` to choose the working folder. If it already holds the snapshot, the download is skipped.

| Script | Produces |
|---|---|
| 01_download.py, 02_split.py | Snapshot, manifest, development and evaluation files |
| rules.py, 03_extract.py (frozen) | trials.csv, analyses.csv |
| 04_analyse.py (frozen) | results.json, comparison.csv, failures.csv, subgroups.csv |
| 05_disagreements.py | Records of 30 disagreements for reading |
| 06_posthoc.py | posthoc.json |
| 07_blinded_sample.py | Blank form and key (never overwrites an existing form) |
| 08_figures.py | Figures 1 to 3 |
| ../06_Validation/independent.py, known_answers.py | independent.json, known.json |

The `reviewed_*.csv` files record readings by the AI system and are not produced by code. `run_all.sh` was run from the saved snapshot in a separate copy of this folder in about 2.5 minutes, and every file in `05_Results` and `06_Validation` was identical. The download step was not repeated.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study wrote the second program and read the samples. This is not verification by a second person, and none exists.

| Check | Result |
|---|---|
| Constructed cases: published interval examples, hand-worked tables, faulty inputs | {{known:passed|i}} of {{known:cases|i}} pass |
| Estimates exchanged at random between trials | {{known:null_agreement|p1}}% agree |
| Both denominators reduced by 2%, 5%, 10%, 20%: percentage outcomes rejected | {{known:denominator_corruption/x0.98/detected|p0}}%, {{known:denominator_corruption/x0.95/detected|p0}}%, {{known:denominator_corruption/x0.9/detected|p0}}%, {{known:denominator_corruption/x0.8/detected|p0}}% |

**Second program, written from the protocol without the study's rules**

| | Study | Second program |
|---|---|---|
| Reconstructable | {{results:primary/est|p1}}% | {{independent:share|p1}}% |
| Agreement with posted estimate | {{results:agreement/main/same_direction/est|p1}}% | {{independent:agreement/share|p1}}% |
| Reversed | {{results:reversal/k|i}} | {{independent:agreement/reversed|i}} |

Same reconstructable-or-not answer in {{independent:same_full|i}} of {{independent:n|i}} trials; most differences are looser matching of groups to arms in the second program.

**Shared pieces.** Eligibility and the choice of posted analysis were taken from the study. The authoring system knew the first program's results.

**AI reading, not blinded.** {{posthoc:reading/comparator/k|i}} of 100 comparator assignments supported. {{posthoc:reading/exclusions/k|i}} of 100 excluded "number" outcomes looked eligible. Of {{posthoc:reading/reversals_n|i}} reversals, {{posthoc:reading/reversals_rule_error|i}} was our error.

**Known rule errors, left in place:** Addendum 1 of the protocol.

**Not checked independently:** eligibility counts, confidence-limit matching, denominators versus participants who started, word list for good and bad outcomes, figures.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] **Complete `06_Validation/blinded_form.csv` for the 60 trials before opening the key.** The paper should not be submitted without this.
- [ ] If possible, ask a second person to do at least 20 of them.
- [ ] Compare with the key, report the result in the manuscript, and replace the statements that verification is pending.
- [ ] Read the manuscript in full and `04_Code/rules.py` in outline. Be able to explain how the comparator is chosen.
- [ ] Open ten trials from `05_Results/reviewed_disagreements.csv`. Do you agree with the cause?
- [ ] Open five trials from `05_Results/reviewed_reversals.csv`.
- [ ] Read Pradhan 2019 in full. It is the closest paper.
- [ ] Repeat the literature search in at least one more database.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI.
- [ ] Decide whether to archive the snapshot, and where.
- [ ] Complete funding, interests, contributions, ethics determination, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** Can a computer work out a trial's treatment effect from the numbers on ClinicalTrials.gov without human judgement, and does the answer match the sponsor's own?
2. **Why it matters.** Reviewers increasingly want to pull trial data automatically. A wrong direction or denominator can change a conclusion.
3. **What was known.** Registry data can be exported, and extraction errors are common in meta-analyses.
4. **What is new.** As far as we found, nobody had measured this for all eligible trials with fixed rules.
5. **Data.** {{flow:records|i}} public records; {{results:primary/n|i}} eligible trials in the evaluation set.
6. **Analyses.** Rules were written on one set, frozen, and applied to another. Effects were compared with posted unadjusted estimates.
7. **Why these.** Freezing the rules prevents tuning them to look good.
8. **Findings.** The effect could be rebuilt in {{results:primary/est|p1}}%. Of {{results:agreement/main/n|i}} with a comparable estimate, {{results:agreement/main/same_direction/est|p1}}% matched. About {{results:reversal/est|p0}}% of posted estimates ran in the opposite direction. The comparator was listed first in {{results:naive_order/wrong/est|p0}}%.
9. **Main limitations.** No human check yet; few trials have a comparable estimate; one AI system did all the work.
10. **What could invalidate it.** If your hand check shows that the comparator or counts are often wrong.
11. **Independently reproduced.** Main results by a second program from the same AI system. Not by a person.
12. **You must verify.** The 60-trial form, above all.
13. **Where to submit.** Suggested order: Research Synthesis Methods; Journal of Clinical Epidemiology; BMC Medical Research Methodology. Scope and rules were not checked.
14. **Fees.** Not checked. Confirm on each journal's site, and whether a route without a publication charge exists.
15. **Expect these objections.** "The rules are too strict." "Agreement with the sponsor is not accuracy." "An AI checked its own work." Answers are in `12_Peer_Review/internal_review.md`.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Methods | No human reference standard | Major | **Unresolved.** Stated in the abstract, limitations and conclusion; form and key prepared |
| 2 | Systematic reviewer | {{results:primary/est|p0}}% depends on strict rules; a person would solve many failures | Major | Agreed and stated. The figure is the share needing no judgement. Trials with one primary outcome: {{posthoc:primary_one_outcome/est|p1}}% |
| 3 | Statistician | Agreement rests on {{results:agreement/main/n|i}} trials, {{results:posted_status/crude or unstated/est|p0}}% of those reconstructed | Major | Stated; intervals given; no claim about the rest |
| 4 | Statistician | "Unadjusted" may hide models | Major | Stated. Six of 30 reviewed disagreements showed signs of this. Trials naming a simple method: {{results:agreement/crude/same_direction/est|p1}}% |
| 5 | Sceptic | Some reversals may be our error | Major | All {{posthoc:reading/reversals_n|i}} were read by the AI system; {{posthoc:reading/reversals_rule_error|i}} was. Without it: {{posthoc:reversal_excluding_rule_error/est|p1}}% (95% CI {{posthoc:reversal_excluding_rule_error/ci|p1}}) |
| 6 | Trialist | Two active arms have no natural reference | Moderate | Stated; these fail unless the arm types differ |
| 7 | Methods | Rules miss eligible trials with unusual units | Moderate | Quantified by reading 100 exclusions; rules not changed after the freeze |
| 8 | Sceptic | Coarse rounding makes agreement easy | Moderate | Random exchange gives {{known:null_agreement|p1}}%; two or more digits gives {{posthoc:two_digits/same/est|p1}}% |
| 9 | Editor | Does it change any meta-analysis? | Moderate | Not tested; stated as a limitation. A natural next study |

**Recommendation:** do not submit until item 1 is done.
=== 10_Supplement/supplement.md
# Supplement

## S1. Reconstructable trials by subgroup
| Group | Trials | Reconstructable, % |
|---|---|---|
| Participant-count field | {{subgroups:factor=Parameter type&level=COUNT_OF_PARTICIPANTS/n|i}} | {{subgroups:factor=Parameter type&level=COUNT_OF_PARTICIPANTS/est|p1}} |
| General number field | {{subgroups:factor=Parameter type&level=NUMBER/n|i}} | {{subgroups:factor=Parameter type&level=NUMBER/est|p1}} |
| One primary outcome (*post hoc*) | {{posthoc:primary_one_outcome/n|i}} | {{posthoc:primary_one_outcome/est|p1}} |
| At least two result groups posted (*post hoc*) | {{posthoc:primary_two_groups_posted/n|i}} | {{posthoc:primary_two_groups_posted/est|p1}} |

All subgroups are in `05_Results/subgroups.csv`.

## S2. Reasons for failure
| Reason | Trials | % of eligible |
|---|---|---|
| Ambiguous reporting | {{results:reasons/ambiguous reporting/k|i}} | {{results:reasons/ambiguous reporting/est|p1}} |
| Arm role unclear | {{results:reasons/arm role unclear/k|i}} | {{results:reasons/arm role unclear/est|p1}} |
| Missing information | {{results:reasons/missing information/k|i}} | {{results:reasons/missing information/est|p1}} |
| Denominator | {{results:reasons/denominator/k|i}} | {{results:reasons/denominator/est|p1}} |
| Survival-analysis percentage | {{results:reasons/time-to-event estimate/k|i}} | {{results:reasons/time-to-event estimate/est|p1}} |
| Model-based percentage | {{results:reasons/model-based estimate/k|i}} | {{results:reasons/model-based estimate/est|p1}} |
| Arithmetic | {{results:reasons/arithmetic/k|i}} | {{results:reasons/arithmetic/est|p2}} |

## S3. Methods matching posted 95% limits
| Method | Matched | Trials | % |
|---|---|---|---|
| Wald, risk difference | {{results:ci/methods/Wald/k|i}} | {{results:ci/methods/Wald/n|i}} | {{results:ci/methods/Wald/est|p1}} |
| Newcombe | {{results:ci/methods/Newcombe/k|i}} | {{results:ci/methods/Newcombe/n|i}} | {{results:ci/methods/Newcombe/est|p1}} |
| Miettinen-Nurminen | {{results:ci/methods/Miettinen-Nurminen/k|i}} | {{results:ci/methods/Miettinen-Nurminen/n|i}} | {{results:ci/methods/Miettinen-Nurminen/est|p1}} |
| Agresti-Caffo | {{results:ci/methods/Agresti-Caffo/k|i}} | {{results:ci/methods/Agresti-Caffo/n|i}} | {{results:ci/methods/Agresti-Caffo/est|p1}} |
| Wald with continuity correction | {{results:ci/methods/Wald, continuity-corrected/k|i}} | {{results:ci/methods/Wald, continuity-corrected/n|i}} | {{results:ci/methods/Wald, continuity-corrected/est|p1}} |
| Log Wald, ratios | {{results:ci/methods/log Wald/k|i}} | {{results:ci/methods/log Wald/n|i}} | {{results:ci/methods/log Wald/est|p1}} |

One posted interval can match several methods.

## S4. Hand-check sample (pending)
Sixty evaluation trials, stratified by result: 10 agreeing, 8 reversed, 10 otherwise different, 12 reconstructed without a comparable estimate and 20 not reconstructed. Because disagreements are over-represented, results must be weighted before they describe all trials.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Rebuilding treatment effects from ClinicalTrials.gov results by fixed rules: how often it works, how often it matches the sponsor's own estimate, and where it fails" as an original research article.

Reviewers increasingly want to take trial results directly from the registry. We wrote fixed rules on a development sample, froze them, and applied them to {{results:primary/n|i}} two-arm trials with a binary primary outcome. The effect could be calculated in {{results:primary/est|p1}}%. Where the sponsor had posted a comparable estimate, {{results:agreement/main/same_direction/est|p1}}% agreed within rounding. The comparator was the first listed group in {{results:naive_order/wrong/est|p1}}% of trials, so a program that relies on the order of the groups would reverse those effects.

The study used public aggregate data. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: completion of the 60-trial hand check, personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
No guideline was written for this design. The items below follow the logic of STROBE for cross-sectional studies, with additions for data extraction. The official STROBE form has not been completed.

| Item | Where | State |
|---|---|---|
| Design and data source with dates | Methods | Done |
| Eligibility and flow | Methods; Results; Figure 1 | Done |
| Extraction rules | Methods; `rules.py` | Done |
| Development and evaluation separated | Methods | Done |
| One primary quantity | Methods | Done |
| Uncertainty, including clustering | Results | Done |
| Prespecified and post hoc analyses distinguished | Throughout; protocol addendum | Done |
| Reference standard | Methods; Limitations | **None; hand check pending** |
| Limitations | Discussion | Done |
| Data and code | Statements | Link: author |
