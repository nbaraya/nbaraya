=== README.md
# P08. Confidence intervals from enlarged synthetic health data
A simulation with a known truth. It asks which corrections give valid 95% intervals when 1 to 1,000 synthetic records are released per real person, and when they fail.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Trace a number:** `NUMERICAL_AUDIT.csv`
- **Every comparison, method and ratio:** `05_Results/coverage_by_contrast.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Six web searches and reading back from the closest papers; not a systematic review |
| Protocol | v1.0 committed before the analysis; deviations and post hoc analyses listed at its end |
| Analysis | Complete; two comparisons for one generator run with fewer repetitions than planned |
| Verification | Two separate programs by the same AI system. **No human verification** |
| Manuscript | Drafted |
| Open | Author's reading and checks, author statements, public code link, journal rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: MODIFY, then PROCEED.** The original question, whether enlarging synthetic data creates false certainty, was answered years ago. It is used as the setting and not claimed. Novelty is modest. The assessment made before the analysis is in `01_Literature/novelty_at_protocol_stage.md`.

**Already known.** Untreated intervals are too narrow. The ratio correction repairs this if the generator is correct (Raab 2018). Generator bias defeats it (Decruyenaere 2023). Health data have been enlarged up to 10 times using combining rules (El Emam 2024). Intervals can be widened by gaps seen on other tasks (Tan and Zrnic 2026).

**Not found.** (1) A separation of repairable and unrepairable loss up to 1,000 times, with generator error known exactly. (2) A test of whether one released number protects analyses outside the panel it was calculated from.

**Defensible contribution**
1. The simple correction was sufficient for the primary generator; our own prediction said otherwise.
2. Refitting the pipeline can protect less than the simple correction when the generator oversmooths.
3. A single quality number can rate a generator safe while many subgroup analyses are badly wrong. This is the most useful and least expected result.

**Do not claim.** Discovery of the problem or of the correction; that failures are common in practice; that the label is a solution.

**Limits of the search.** Web, arXiv and Crossref on 2026-12-28. No database such as Embase or Scopus. For most papers only the abstract or record was seen.
=== DATA_PROVENANCE.md
# Data provenance
| | |
|---|---|
| Source | NHANES 2017-2018 public-use files, US National Center for Health Statistics |
| Retrieved | 2026-12-28, no account or agreement |
| Files, addresses, SHA-256 | `03_Data/population_summary.json` |
| People | Examined adults aged 20 or older with complete data on nine variables: 4,671 |
| Use | Their survey-weighted joint distribution is the "true" population; all samples and synthetic data are simulated from it |
| Privacy | Public, de-identified; raw files are not stored here and are downloaded by `04_Code/population.py` |
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `PROTOCOL.md` before the analysis. Internal; not publicly preregistered.

- **Independent unit:** the simulated real sample.
- **Primary outcome:** coverage of 95% intervals for the difference in diabetes prevalence by obesity, at ratios 1, 5, 10, 100 and 1,000; sequential trees, 1,000 real people, 2,500 repetitions.
- **Decision rule at 1,000:** restored if the whole interval for coverage is above 92.5%, failed if wholly below, otherwise inconclusive.
- **Key secondary outcome:** mean coverage over 24 subgroup comparisons and the share below 90%, ratio against label correction.
- **Intervals:** Wilson for proportions; variation between repetitions for family means.
- **Multiplicity:** one primary outcome; everything else is descriptive.
- **Deviations and post hoc analyses:** end of `PROTOCOL.md`.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Set `WORK` to choose the working folder. Conditions already saved there are skipped. The simulations take about {{derived:cpu_minutes|i}} minutes on one core, and the rest about ten.

| Script in `04_Code` | Produces |
|---|---|
| population.py | Downloads NHANES; population file and `03_Data/population_summary.json` |
| generators.py, contrasts.py | Generators; definitions of all comparisons |
| simulate.py, numeric_sensitivity.py | One file per condition |
| analyse.py | results.json, coverage and diagnostic tables |
| posthoc.py | posthoc.json |
| derived.py | derived.json: regrouped values for the text |
| figures.py | Figures 1 to 3 and `08_Tables/full_*.csv` |
| ../06_Validation/verify.py, verify_failures.py | verification.json, verify_failures.json |

`run_all.sh` was run in a separate copy of this folder from the saved simulation files; every file in `05_Results` and `08_Tables` was identical. The simulation step was repeated for two of the 16 conditions (logistic regression and Chow-Liu tree, 5,000 people) and gave identical estimates. The other conditions and the download were not repeated.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study wrote the checking programs and knew the results. This is not verification by a second person, and none exists.

**{{verification:passed|i}} of {{verification:total|i}} checks in `verify.py` passed; both checks in `verify_failures.py` passed.**

**Repeating the simulation with separate code** (synthetic people created one record at a time, no shared functions, different random numbers)

| Quantity | Study, coverage % | Separate program, coverage % | Repetitions |
|---|---|---|---|
| Sequential trees, untreated, ratio 1 | {{verification:checks/1/reported|p1}} | {{verification:checks/1/independent|p1}} | {{verification:checks/1/reps|i}} |
| Sequential trees, corrected, ratio 1 | {{verification:checks/2/reported|p1}} | {{verification:checks/2/independent|p1}} | {{verification:checks/2/reps|i}} |
| Sequential trees, untreated, ratio 100 | {{verification:checks/3/reported|p1}} | {{verification:checks/3/independent|p1}} | {{verification:checks/3/reps|i}} |
| Sequential trees, corrected, ratio 100 | {{verification:checks/4/reported|p1}} | {{verification:checks/4/independent|p1}} | {{verification:checks/4/reps|i}} |
| Chow-Liu tree, corrected, primary comparison, ratio 100 | {{verify_failures:0/reported_coverage|p1}} | {{verify_failures:0/independent_coverage|p1}} | {{verify_failures:0/reps|i}} |
| Logistic regression, 5,000 people, hypertension by obesity under 50, corrected | {{verify_failures:1/reported_coverage|p1}} | {{verify_failures:1/independent_coverage|p1}} | {{verify_failures:1/reps|i}} |

The last row used 40 synthetic records per person in the separate program and 100 in the study, to save memory.

**Known answers.** For a generator that resamples real records, theory gives {{verification:checks/8/theory|p1}}% untreated coverage at ratio 1,000; we observed {{verification:checks/8/observed|p1}}%, {{verification:checks/10/observed|p1}}% and {{verification:checks/12/observed|p1}}% with 500, 1,000 and 5,000 people. The label was exactly 0. The population truth was recalculated from person records. Mean squared error equalled the sum of its parts.

**Deliberately broken inputs, all detected.** A generator that halves every association: corrected coverage {{verification:checks/16/coverage|p1}}% and label {{verification:checks/17/d2|f2}}. A real sample size overstated four times: {{verification:checks/18/coverage|p1}}%. A wrong truth: {{verification:checks/19/coverage|p1}}%.

**First-run failure.** `verify_failures.py` first reported "failed" for both checks, because a full-precision truth was compared with a rounded one at too fine a tolerance. The coverages agreed. The tolerance was corrected and the script rerun.

**Not checked independently:** ratio 1,000 by record-level simulation (only against theory for the control generator, and by rescoring saved estimates); the adversarial forest, combining rules, bootstrap and label under a biased generator; the numeric-data sensitivity analysis; figures, beyond looking at them.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain Table 3.
- [ ] Work through one correction by hand: 1,000 real people, 100,000 synthetic records, so multiply the standard error by √101, about 10.
- [ ] Read Raab 2018 and Decruyenaere 2023 in full. Confirm that the paper credits them correctly.
- [ ] Read Tan and Zrnic 2026 and El Emam 2024, the next closest.
- [ ] Repeat the literature search in at least one medical and one statistical database.
- [ ] Ask a statistician to review the label formula and `04_Code/generators.py`.
- [ ] Run `sh run_all.sh` once.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI or arXiv page, and whether preprints have since been published.
- [ ] Complete funding, interests, contributions, ethics determination, ORCID and code link.
- [ ] Check the target journal's current rules, including those on AI use.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** If a program trained on 1,000 real patients produces a million synthetic ones, how can a researcher still get an honest confidence interval, and when is that impossible?
2. **Why it matters.** The interval from a million rows looks extremely precise. All of that extra precision is false.
3. **What was known.** The problem, and a simple correction: multiply the standard error by √(1 + synthetic records per real person). Also that a biased generator defeats it.
4. **What is new.** We separated the repairable from the unrepairable part up to 1,000 times, compared remedies, and tested whether one quality number from the data owner protects analyses the owner did not check. The novelty is modest.
5. **Data.** A population built from 4,671 adults in the public NHANES survey, 2017-2018, so that the truth is known.
6. **Analyses.** Repeated real samples, four generators, five ratios, seven types of interval. We counted how often each interval contained the truth.
7. **Why these.** Coverage can only be measured when the truth is known, which requires simulation.
8. **Findings.** Untreated coverage at 1,000 times was {{derived:primary/cart/1000/naive/1000/est|p1}}% and corrected coverage {{derived:primary/cart/1000/ratio/1000/est|p1}}%. We had predicted that the correction would fail; it did not. With a generator that lost the association it was {{derived:primary/chowliu/1000/ratio/1000/est|p1}}%, and bootstrapping did not rescue it. The quality number rated one generator safe although {{derived:family/logit/5000/label/subgroup/below90|i}} of 24 subgroup results were badly covered.
9. **Main limitations.** One population, few categorized variables, no deep-learning generator. The failing generators have known weaknesses.
10. **What could invalidate it.** An error in how a generator was programmed, or a population so simple that the results do not carry over to real records.
11. **Independently reproduced.** The main result and two main failures, by separate programs from the same AI system. Not by a person.
12. **You must verify.** The credit given to earlier work, the correction by hand, and the references.
13. **Where to submit.** Suggested order: Statistics in Medicine (ambitious); Journal of Biomedical Informatics (realistic); International Journal of Medical Informatics (fallback). A top general journal is unlikely, because the central problem is known. BMC Medical Research Methodology also fits well but charges every author.
14. **Fees.** The three suggested journals are not in the Directory of Open Access Journals, so a route without a fee probably exists; confirm on each journal's site. BMC Medical Research Methodology lists up to USD 3,090.
15. **Expect these objections.** "This is known." "The failing generators are straw men." "Your panel was too narrow." "No deep generators." Answers are in `12_Peer_Review/internal_review.md`.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | The failure and the correction are known | Major | Agreed. The paper says so in the introduction and discussion and claims three narrower points |
| 2 | Statistician | A main-effects model must miss interactions; a Chow-Liu tree must drop links. The failures are built in | Major | **Partly resolved.** Stated in the limitations: they show what can happen, not how often. The point is that the quality number did not reveal it |
| 3 | Sceptic | A panel with subgroup comparisons would have caught it | Major | Tested post hoc: it did, with mean coverage {{posthoc:subgroup_label/logit_5000/mean|p1}}%, but one comparison stayed at {{posthoc:subgroup_label/logit_5000/min|p1}}% |
| 4 | Machine-learning reviewer | No deep or differentially private generator | Major | **Unresolved.** Stated. Computing limits; an obvious next study |
| 5 | Applied researcher | Nine categorized variables are unlike real records | Major | **Unresolved.** A numeric sensitivity analysis found one comparison at {{derived:numeric/min|p1}}% even for the primary generator |
| 6 | Statistician | The label has no theory | Moderate | Stated in the methods; not recommended as a general solution |
| 7 | Statistician | The bootstrap failure is known behaviour under bias | Moderate | Agreed; reported because custodians may expect it to help. A bias-corrected version did no better (supplement S2) |
| 8 | Methods | Mean coverage hides failures and offsets high with low values | Major | Changed: counts below 90% and the minimum added to the text, Table 3 and Figure 2 |
| 9 | Methods | Small-sample interval problems are confused with synthesis | Moderate | Real-sample results added to the limitations and supplement S1 |
| 10 | Editor | An earlier Figure 3 showed squared error, hard to read | Minor | Replaced by effective sample size |
| 11 | Methods | Fewer repetitions than planned for one generator | Moderate | Disclosed in the methods, table notes and protocol; intervals shown |
| 12 | Privacy | Releasing d² or answering checks leaks information | Moderate | Stated; not evaluated |

**Recommendation:** suitable for a methods or informatics journal after the author's checks. Objections 4 and 5 are the likeliest reasons for rejection.
=== 10_Supplement/supplement.md
# Supplement
All values are coverage in percent with 1,000 synthetic records per real person unless stated.

## S1. The 24 subgroup comparisons
| Generator | Real people | Real sample, mean (minimum) | Ratio, mean (minimum) | Label, mean (minimum) | Conservative label, mean (minimum) |
|---|---|---|---|---|---|
| Sequential trees | 500 | {{derived:family/cart/500/real/subgroup/mean|p1}} ({{derived:family/cart/500/real/subgroup/min|p1}}) | {{derived:family/cart/500/ratio/subgroup/mean|p1}} ({{derived:family/cart/500/ratio/subgroup/min|p1}}) | {{derived:family/cart/500/label/subgroup/mean|p1}} ({{derived:family/cart/500/label/subgroup/min|p1}}) | {{derived:family/cart/500/union/subgroup/mean|p1}} ({{derived:family/cart/500/union/subgroup/min|p1}}) |
| Sequential trees | 1,000 | {{derived:family/cart/1000/real/subgroup/mean|p1}} ({{derived:family/cart/1000/real/subgroup/min|p1}}) | {{derived:family/cart/1000/ratio/subgroup/mean|p1}} ({{derived:family/cart/1000/ratio/subgroup/min|p1}}) | {{derived:family/cart/1000/label/subgroup/mean|p1}} ({{derived:family/cart/1000/label/subgroup/min|p1}}) | {{derived:family/cart/1000/union/subgroup/mean|p1}} ({{derived:family/cart/1000/union/subgroup/min|p1}}) |
| Sequential trees | 5,000 | {{derived:family/cart/5000/real/subgroup/mean|p1}} ({{derived:family/cart/5000/real/subgroup/min|p1}}) | {{derived:family/cart/5000/ratio/subgroup/mean|p1}} ({{derived:family/cart/5000/ratio/subgroup/min|p1}}) | {{derived:family/cart/5000/label/subgroup/mean|p1}} ({{derived:family/cart/5000/label/subgroup/min|p1}}) | {{derived:family/cart/5000/union/subgroup/mean|p1}} ({{derived:family/cart/5000/union/subgroup/min|p1}}) |
| Logistic regression | 500 | {{derived:family/logit/500/real/subgroup/mean|p1}} ({{derived:family/logit/500/real/subgroup/min|p1}}) | {{derived:family/logit/500/ratio/subgroup/mean|p1}} ({{derived:family/logit/500/ratio/subgroup/min|p1}}) | {{derived:family/logit/500/label/subgroup/mean|p1}} ({{derived:family/logit/500/label/subgroup/min|p1}}) | {{derived:family/logit/500/union/subgroup/mean|p1}} ({{derived:family/logit/500/union/subgroup/min|p1}}) |
| Logistic regression | 1,000 | {{derived:family/logit/1000/real/subgroup/mean|p1}} ({{derived:family/logit/1000/real/subgroup/min|p1}}) | {{derived:family/logit/1000/ratio/subgroup/mean|p1}} ({{derived:family/logit/1000/ratio/subgroup/min|p1}}) | {{derived:family/logit/1000/label/subgroup/mean|p1}} ({{derived:family/logit/1000/label/subgroup/min|p1}}) | {{derived:family/logit/1000/union/subgroup/mean|p1}} ({{derived:family/logit/1000/union/subgroup/min|p1}}) |
| Logistic regression | 5,000 | {{derived:family/logit/5000/real/subgroup/mean|p1}} ({{derived:family/logit/5000/real/subgroup/min|p1}}) | {{derived:family/logit/5000/ratio/subgroup/mean|p1}} ({{derived:family/logit/5000/ratio/subgroup/min|p1}}) | {{derived:family/logit/5000/label/subgroup/mean|p1}} ({{derived:family/logit/5000/label/subgroup/min|p1}}) | {{derived:family/logit/5000/union/subgroup/mean|p1}} ({{derived:family/logit/5000/union/subgroup/min|p1}}) |
| Chow-Liu tree | 500 | {{derived:family/chowliu/500/real/subgroup/mean|p1}} ({{derived:family/chowliu/500/real/subgroup/min|p1}}) | {{derived:family/chowliu/500/ratio/subgroup/mean|p1}} ({{derived:family/chowliu/500/ratio/subgroup/min|p1}}) | {{derived:family/chowliu/500/label/subgroup/mean|p1}} ({{derived:family/chowliu/500/label/subgroup/min|p1}}) | {{derived:family/chowliu/500/union/subgroup/mean|p1}} ({{derived:family/chowliu/500/union/subgroup/min|p1}}) |
| Chow-Liu tree | 1,000 | {{derived:family/chowliu/1000/real/subgroup/mean|p1}} ({{derived:family/chowliu/1000/real/subgroup/min|p1}}) | {{derived:family/chowliu/1000/ratio/subgroup/mean|p1}} ({{derived:family/chowliu/1000/ratio/subgroup/min|p1}}) | {{derived:family/chowliu/1000/label/subgroup/mean|p1}} ({{derived:family/chowliu/1000/label/subgroup/min|p1}}) | {{derived:family/chowliu/1000/union/subgroup/mean|p1}} ({{derived:family/chowliu/1000/union/subgroup/min|p1}}) |
| Chow-Liu tree | 5,000 | {{derived:family/chowliu/5000/real/subgroup/mean|p1}} ({{derived:family/chowliu/5000/real/subgroup/min|p1}}) | {{derived:family/chowliu/5000/ratio/subgroup/mean|p1}} ({{derived:family/chowliu/5000/ratio/subgroup/min|p1}}) | {{derived:family/chowliu/5000/label/subgroup/mean|p1}} ({{derived:family/chowliu/5000/label/subgroup/min|p1}}) | {{derived:family/chowliu/5000/union/subgroup/mean|p1}} ({{derived:family/chowliu/5000/union/subgroup/min|p1}}) |
| Adversarial forest | 500 | {{derived:family/arf/500/real/subgroup/mean|p1}} ({{derived:family/arf/500/real/subgroup/min|p1}}) | {{derived:family/arf/500/ratio/subgroup/mean|p1}} ({{derived:family/arf/500/ratio/subgroup/min|p1}}) | {{derived:family/arf/500/label/subgroup/mean|p1}} ({{derived:family/arf/500/label/subgroup/min|p1}}) | {{derived:family/arf/500/union/subgroup/mean|p1}} ({{derived:family/arf/500/union/subgroup/min|p1}}) |
| Adversarial forest | 1,000 | {{derived:family/arf/1000/real/subgroup/mean|p1}} ({{derived:family/arf/1000/real/subgroup/min|p1}}) | {{derived:family/arf/1000/ratio/subgroup/mean|p1}} ({{derived:family/arf/1000/ratio/subgroup/min|p1}}) | {{derived:family/arf/1000/label/subgroup/mean|p1}} ({{derived:family/arf/1000/label/subgroup/min|p1}}) | {{derived:family/arf/1000/union/subgroup/mean|p1}} ({{derived:family/arf/1000/union/subgroup/min|p1}}) |
| Adversarial forest | 5,000 | {{derived:family/arf/5000/real/subgroup/mean|p1}} ({{derived:family/arf/5000/real/subgroup/min|p1}}) | {{derived:family/arf/5000/ratio/subgroup/mean|p1}} ({{derived:family/arf/5000/ratio/subgroup/min|p1}}) | {{derived:family/arf/5000/label/subgroup/mean|p1}} ({{derived:family/arf/5000/label/subgroup/min|p1}}) | {{derived:family/arf/5000/union/subgroup/mean|p1}} ({{derived:family/arf/5000/union/subgroup/min|p1}}) |

## S2. Custodian-side remedies, 1,000 real people
| Generator | Comparison | Raghunathan's rule | Large-sample rule | Bootstrap | Bootstrap, bias-corrected |
|---|---|---|---|---|---|
| Sequential trees | Primary | {{derived:primary/cart/1000/mi_Tf/1000/est|p1}} | {{derived:primary/cart/1000/mi_Tp/1000/est|p1}} | {{derived:primary/cart/1000/boot/1000/est|p1}} | {{derived:primary/cart/1000/boot_bc/1000/est|p1}} |
| | Subgroups, mean | {{derived:family/cart/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/cart/1000/mi_Tp/subgroup/mean|p1}} | {{derived:family/cart/1000/boot/subgroup/mean|p1}} | {{derived:family/cart/1000/boot_bc/subgroup/mean|p1}} |
| Logistic regression | Primary | {{derived:primary/logit/1000/mi_Tf/1000/est|p1}} | {{derived:primary/logit/1000/mi_Tp/1000/est|p1}} | {{derived:primary/logit/1000/boot/1000/est|p1}} | {{derived:primary/logit/1000/boot_bc/1000/est|p1}} |
| | Subgroups, mean | {{derived:family/logit/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/logit/1000/mi_Tp/subgroup/mean|p1}} | {{derived:family/logit/1000/boot/subgroup/mean|p1}} | {{derived:family/logit/1000/boot_bc/subgroup/mean|p1}} |
| Chow-Liu tree | Primary | {{derived:primary/chowliu/1000/mi_Tf/1000/est|p1}} | {{derived:primary/chowliu/1000/mi_Tp/1000/est|p1}} | {{derived:primary/chowliu/1000/boot/1000/est|p1}} | {{derived:primary/chowliu/1000/boot_bc/1000/est|p1}} |
| | Subgroups, mean | {{derived:family/chowliu/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/chowliu/1000/mi_Tp/subgroup/mean|p1}} | {{derived:family/chowliu/1000/boot/subgroup/mean|p1}} | {{derived:family/chowliu/1000/boot_bc/subgroup/mean|p1}} |
| Adversarial forest | Primary | {{derived:primary/arf/1000/mi_Tf/1000/est|p1}} | {{derived:primary/arf/1000/mi_Tp/1000/est|p1}} | {{derived:primary/arf/1000/boot/1000/est|p1}} | {{derived:primary/arf/1000/boot_bc/1000/est|p1}} |
| | Subgroups, mean | {{derived:family/arf/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/arf/1000/mi_Tp/subgroup/mean|p1}} | {{derived:family/arf/1000/boot/subgroup/mean|p1}} | {{derived:family/arf/1000/boot_bc/subgroup/mean|p1}} |

Repetitions: 200 (rules) and 100 (bootstrap) for the adversarial forest; 1,000 for the others, except 2,500 for rules with sequential trees.

## S3. No true difference (hypertension by coin flip), 1,000 real people: significant results, %
| Generator | Real sample | Untreated, ratio 1 | Untreated, ratio 1,000 | Ratio | Label |
|---|---|---|---|---|---|
| Sequential trees | {{derived:null/cart/real/1000/reject|p1}} | {{derived:null/cart/naive/1/reject|p1}} | {{derived:null/cart/naive/1000/reject|p1}} | {{derived:null/cart/ratio/1000/reject|p1}} | {{derived:null/cart/label/1000/reject|p1}} |
| Logistic regression | {{derived:null/logit/real/1000/reject|p1}} | {{derived:null/logit/naive/1/reject|p1}} | {{derived:null/logit/naive/1000/reject|p1}} | {{derived:null/logit/ratio/1000/reject|p1}} | {{derived:null/logit/label/1000/reject|p1}} |
| Chow-Liu tree | {{derived:null/chowliu/real/1000/reject|p1}} | {{derived:null/chowliu/naive/1/reject|p1}} | {{derived:null/chowliu/naive/1000/reject|p1}} | {{derived:null/chowliu/ratio/1000/reject|p1}} | {{derived:null/chowliu/label/1000/reject|p1}} |
| Adversarial forest | {{derived:null/arf/real/1000/reject|p1}} | {{derived:null/arf/naive/1/reject|p1}} | {{derived:null/arf/naive/1000/reject|p1}} | {{derived:null/arf/ratio/1000/reject|p1}} | {{derived:null/arf/label/1000/reject|p1}} |

## S4. Rare outcome (macroalbuminuria by diabetes), 1,000 real people
| Generator | Real sample | Ratio | Label | Conservative label |
|---|---|---|---|---|
| Sequential trees | {{derived:rare/cart/real/1000/est|p1}} | {{derived:rare/cart/ratio/1000/est|p1}} | {{derived:rare/cart/label/1000/est|p1}} | {{derived:rare/cart/union/1000/est|p1}} |
| Logistic regression | {{derived:rare/logit/real/1000/est|p1}} | {{derived:rare/logit/ratio/1000/est|p1}} | {{derived:rare/logit/label/1000/est|p1}} | {{derived:rare/logit/union/1000/est|p1}} |
| Chow-Liu tree | {{derived:rare/chowliu/real/1000/est|p1}} | {{derived:rare/chowliu/ratio/1000/est|p1}} | {{derived:rare/chowliu/label/1000/est|p1}} | {{derived:rare/chowliu/union/1000/est|p1}} |
| Adversarial forest | {{derived:rare/arf/real/1000/est|p1}} | {{derived:rare/arf/ratio/1000/est|p1}} | {{derived:rare/arf/label/1000/est|p1}} | {{derived:rare/arf/union/1000/est|p1}} |

## S5. Formulas
The estimate from m = rn synthetic records has untreated variance V. If the generator reproduces the real sample's information, the estimate varies around the truth with variance of about V(1 + r): V for the synthetic draw and rV for the real sample of size n. If the squared gap between generator and real estimate averages d² real-sample variances, adding it gives V(1 + r(1 + d²)). This treats the gap as random, with the same average size for every comparison, and as unrelated to the sampling error. The study shows cases where the first two assumptions are wrong.

## S6. Empty groups
Estimates that could not be calculated because a group was empty were counted as non-coverage. This occurred in at most {{derived:max_undefined_n1000|p1}}% of repetitions for any comparison, method and ratio with 1,000 or more real people, and in at most {{derived:max_undefined|p1}}% with 500.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Confidence intervals from enlarged synthetic health data: what a sample-size correction repairs, what it cannot, and why one quality score can mislead" as an original research article.

A synthetic health dataset can be made as large as one likes, but it holds no more information than the real records behind it. That is known, and so is a correction for it. We asked how far the correction can be trusted. In a simulation with a known truth, coverage of 95% intervals at 1,000 synthetic records per real person was {{derived:primary/cart/1000/naive/1000/est|p1}}% untreated and {{derived:primary/cart/1000/ratio/1000/est|p1}}% corrected for the primary generator, but {{derived:primary/chowliu/1000/ratio/1000/est|p1}}% for a generator that often lost the association. A single quality number released by the data owner rated another generator safe although {{derived:family/logit/5000/label/subgroup/below90|i}} of 24 subgroup comparisons had coverage below 90%.

The study used public survey data and simulation. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
Items follow the ADEMP structure for simulation studies (Morris, White and Crowther 2019). No official form was completed.

| Item | Where | State |
|---|---|---|
| Aims | Introduction | Done |
| Data-generating mechanism | Methods, population | Done |
| Estimands and their true values | Methods; `05_Results/coverage_by_contrast.csv` | Done |
| Methods compared | Methods; supplement S5 | Done |
| Performance measures | Methods | Done |
| Number of repetitions justified | Methods; protocol | Done |
| Monte Carlo uncertainty | Table 1, Figure 1, results files | Done; not shown in Tables 2 and 3 |
| Failures to estimate | Supplement S6 | Done |
| Seeds and software | Protocol; `../shared/requirements.lock` | Done |
| Prespecified and post hoc analyses distinguished | Throughout; protocol | Done |
| Limitations | Discussion | Done |
| Code | Statement | Link: author |
