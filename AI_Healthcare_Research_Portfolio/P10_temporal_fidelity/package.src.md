=== README.md
# P10. Do synthetic health surveys keep changes over time?
Synthesizes two NHANES cycles and asks whether the change between them survives: first with the real change, then with trends of known size.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`, and the addenda at the end of `PROTOCOL.md`
- **Rerun:** `JOBS=4 sh run_all.sh`
- **Reuse:** `04_Code/lib.py` (survey contrast, bootstrap, generators, known-trend experiment)
- **Trace a number:** `NUMERICAL_AUDIT.csv`. All cells and statistics: `05_Results/real.csv`, `05_Results/known.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Web, arXiv, Crossref and PubMed searches on one day; nearly all papers read as abstracts only |
| Protocol | v1.0 with main code committed and pushed before any result from the study cycles; deviations, two corrected faults and post hoc analyses listed at its end |
| Analysis | Complete. Neural generators only 12 and 8 files per design, real cycles only |
| Verification | Main results recomputed with separate code by the same AI system. **No human verification** |
| Manuscript | Drafted |
| Open | Author's reading and checks, author statements, ethics determination, public code link, journal rules |
=== DATA_PROVENANCE.md
# Data provenance
**Source.** National Health and Nutrition Examination Survey (NHANES), public files, National Center for Health Statistics. Files DEMO, GHB, BMX, BPX, TCHOL, DIQ and SMQ. Address, size and SHA-256 of all 49 files are in `05_Results/files.json`. US government public data. No raw data are stored here.

| Cycle | Examined adults >=20 | Complete records | HbA1c missing | Strata / PSUs | Use |
|---|---|---|---|---|---|
| 2005-2006 | {{flow:D/examined|i}} | {{flow:D/complete|i}} | {{flow:D/a1c_missing|i}} | {{flow:D/strata|i}} / {{flow:D/psus|i}} | Secondary, documented shift |
| 2007-2008 | {{flow:E/examined|i}} | {{flow:E/complete|i}} | {{flow:E/a1c_missing|i}} | {{flow:E/strata|i}} / {{flow:E/psus|i}} | Secondary, documented shift |
| 2009-2012 | not reported | | | | Development of code only |
| 2013-2014 | {{flow:H/examined|i}} | {{flow:H/complete|i}} | {{flow:H/a1c_missing|i}} | {{flow:H/strata|i}} / {{flow:H/psus|i}} | Primary |
| 2015-2016 | {{flow:I/examined|i}} | {{flow:I/complete|i}} | {{flow:I/a1c_missing|i}} | {{flow:I/strata|i}} / {{flow:I/psus|i}} | Secondary |
| 2017-2018 | {{flow:J/examined|i}} | {{flow:J/complete|i}} | {{flow:J/a1c_missing|i}} | {{flow:J/strata|i}} / {{flow:J/psus|i}} | Primary |

**Laboratory comparability.** Read on CDC pages on 2026-12-28 (GHB documentation for 2011, 2013, 2015, 2017, 2017-March 2020 and 2021-2023; HbA1c advisory of March 2012; laboratory method file 2013). The reasoning is in `PROTOCOL.md`. The 2017-March 2020 page was read through a summarising tool.

**Weights.** WTMEC2YR, the examination weight. Incomplete records were dropped without reweighting.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt        # torch: use the CPU build
JOBS=4 sh run_all.sh
```
Needs pandoc for the documents, internet access for the first step, about 1 GB of memory and roughly 2 to 3 CPU-hours.

| Part of `run.py` | Produces |
|---|---|
| flow, truth | `flow.json`, `truth.json` |
| real:primary, early, late, assay | `real_*.csv.gz` (one row per synthetic file) |
| boot | `boot.csv.gz` |
| known:CELL | `known_CELL.csv.gz` |
| diag | `diag.csv.gz` |
| posthoc, carried | `posthoc.csv.gz`, `carried.csv.gz` |
| deep:KIND:DESIGN:N | `deep_*.csv.gz` |

`summarise.py` turns these into `real.csv`, `known.csv`, `diagnostics.csv` and `summary.json`; `figures.py` draws the figures.

**Limits.** `JOBS=4 sh run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted, including the download. Every result value matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. The original analysis was run in parts. After the copula was corrected, its rows in `real_primary.csv.gz` were replaced by a rerun with the same seeds; an unaffected cell was confirmed to reproduce. Neural generators may differ slightly on other hardware.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study, with a separately written program (`06_Validation/verify.py`). This is not verification by a second person, nor by a separate agent.

| Check | Study | Check | Agrees |
|---|---|---|---|
| Complete records, primary cycles | {{flow:H/complete|i}}, {{flow:J/complete|i}} | {{validation:n/0|i}}, {{validation:n/1|i}} | Yes |
| Real change in the 90th percentile, percentile by interpolation | {{validation:real_contrast/saved|f4}} | {{validation:real_contrast/check|f4}} | Yes |
| Design standard error: bootstrap against stratified jackknife | {{validation:design_se/bootstrap|f4}} | {{validation:design_se/jackknife|f4}} | Close, as expected |
| Mean distortion, separate trees (own tree code, 40 files) | {{validation:real_distortion_sep/saved_mean|s3}} | {{validation:real_distortion_sep/check_mean|s3}} | Within chance |
| Its standard deviation | {{validation:real_distortion_sep/saved_sd|f3}} | {{validation:real_distortion_sep/check_sd|f3}} | Yes |
| Mean distortion, conditioned trees | {{validation:real_distortion_cond/saved_mean|s3}} | {{validation:real_distortion_cond/check_mean|s3}} | Within chance |
| Its standard deviation | {{validation:real_distortion_cond/saved_sd|f3}} | {{validation:real_distortion_cond/check_sd|f3}} | Yes |
| Transmission at 0.2, separate (own splits and trend, 100 splits) | {{validation:transmission_sep/saved|f2}} | {{validation:transmission_sep/check|f2}} ({{validation:transmission_sep/check_interval|f2}}) | Yes |
| Transmission at 0.2, conditioned | {{validation:transmission_cond/saved|f2}} | {{validation:transmission_cond/check|f2}} ({{validation:transmission_cond/check_interval|f2}}) | Yes |

| Known answer | Expected | Found |
|---|---|---|
| Percentile of a uniform distribution | 5.75 | {{validation:quantile_uniform/check|f2}} |
| Perfect generator (redraws real records): transmission | 1 | {{validation:perfect_generator/transmission|f2}} ({{validation:perfect_generator/interval|f2}}) |
| Broken on purpose (cycle labels scrambled before training) | 0 | {{validation:cycle_blind_generator/transmission|f2}} ({{validation:cycle_blind_generator/interval|f2}}) |
| No imposed trend: mean synthetic change, conditioned trees | 0 | {{known:cell=cart_res_cond&stat=p90&delta=0/syn|s3}} |
| Same, separate trees | 0 | {{known:cell=cart_res_sep&stat=p90&delta=0/syn|s3}} |
| Same, conditioned copula after correction (+0.12 before) | 0 | {{known:cell=copula_res_cond&stat=p90&delta=0/syn|s3}} |

**Faults found and corrected during the work.** (1) A seed function discarded the replicate number, so all known-trend replicates were identical. (2) Tied values in the copula were ranked in file order, which created a false trend. Both are described in `PROTOCOL.md`; affected results were discarded and rerun. A check now stops the program if replicates are identical.

**Not checked separately.** Adversarial forest, copula, TVAE, CTGAN, weighted-fit and weight-as-column variants, the fidelity measures, the whole-process bootstrap, post hoc analyses, and the reading of CDC documentation. The check used the study's variable list, exclusions and trend shape.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain transmission, distortion, and separate versus conditioned generators without notes.
- [ ] Decide whether you agree that 2013-2014 and 2017-2018 are comparable for HbA1c, and that 2021-2023 should be excluded. Read the CDC documentation pages.
- [ ] As a clinician: is a 0.2-point change in the 90th percentile a sensible benchmark? It was chosen by the AI system.
- [ ] Read Mathur 2024, the RANDS report 2025, Kapar 2026 and Thomas 2022 in full. Check that none already reports a between-cycle contrast.
- [ ] Read the addenda in `PROTOCOL.md`, especially the two corrected faults, and decide whether you are satisfied with how they were handled.
- [ ] Rerun `06_Validation/verify.py` and at least one part of `run.py`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI.
- [ ] Ask a survey statistician to look at the bootstrap and at training on a weighted draw.
- [ ] Obtain an institutional determination on human-subjects review.
- [ ] Complete funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** If someone releases a synthetic copy of a health survey done twice, does the change between the two rounds survive?
2. **Why it matters.** Surveys are repeated to see change. Synthetic copies are judged on how much they look like the data, not on whether change is kept.
3. **What was known.** Synthetic data can match single variables and still distort relationships. A model given a group label as one column among many can shrink the difference between groups. Ignoring survey weights biases results.
4. **What is new.** We found no study that compared the error added to a survey trend with the survey's own error, or that planted a known trend and measured what came through.
5. **Data.** NHANES 2013-2014 and 2017-2018, {{flow:H/complete|i}} and {{flow:J/complete|i}} adults, ten variables.
6. **Analyses.** Hundreds of synthetic copies from several generators, trained by cycle or on both cycles at once, with and without weights. Then known trends planted in the same records.
7. **Why these.** With real cycles nobody knows the true change. A planted trend gives a right answer.
8. **Findings.**
   - One synthetic copy added error of {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} (separate) and {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio|f2}} (conditioned) times the survey's own standard error. We had expected less than 1.
   - Trees trained by cycle kept a planted 0.2-point trend ({{known:cell=cart_res_sep&stat=p90&delta=0.2/trans|f2}} of it). Trees given cycle as a column kept {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|f2}}.
   - Training only the HbA1c model by cycle repaired this.
   - Usual fidelity scores did not show the loss.
   - Ignoring weights doubled the real change.
9. **Main limitations.** One outcome, ten variables, default settings, a planted trend that is the unfavourable case, no privacy assessment.
10. **What could invalidate it.** A generator with better settings may lose nothing. The adversarial forest lost little.
11. **Reproduced separately.** The real change, its standard error, and the main transmission results, by a second program from the same AI system. Not by a person.
12. **You must verify.** See `AUTHOR_REVIEW_CHECKLIST.md`.
13. **Where to submit.** See `PUBLICATION_STRATEGY.md`.
14. **Expect these objections.** "Known shrinkage." "Artificial trend." "Only trees." Answers are in `12_Peer_Review/internal_review.md`.
=== PUBLICATION_STRATEGY.md
# Publication strategy
Titles that do not require a fee come first. Facts are from `shared/journals.csv` (2026-12-28).

| Order | Journal | Why | Fee | What was confirmed |
|---|---|---|---|---|
| 1 | JAMIA | Published the closest calendar-time study (Thomas 2022) | Hybrid; open access optional | Limits read on the official page: 4,000 words, 250-word abstract, 4 tables, 6 figures |
| 2 | Journal of Biomedical Informatics | Methods and evaluation of synthetic data | Probably hybrid, not confirmed | Nothing on the journal's own site |
| 3 | Statistics in Medicine | Published synthetic trial data work (Petrakos 2025) | Probably hybrid, not confirmed | Nothing on the journal's own site |
| 4 | International Journal of Medical Informatics | Fallback | Probably hybrid, not confirmed | Nothing |
| Last | BMC Medical Research Methodology | Good fit, but charges every author | USD 3,090 maximum | Fee from DOAJ |

The manuscript would need JAMIA's section names (Objective, Materials and Methods, Results, Discussion, Conclusion). P08 also suggests Journal of Biomedical Informatics; do not send both there at once.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | Shrinkage toward no difference in a pooled model is textbook knowledge | Major | Agreed; cited and not claimed. The contribution is its size for a survey trend, its dependence on whether other variables carry the change, and its invisibility to usual checks |
| 2 | Epidemiologist | The planted trend acts on HbA1c alone, the worst case. In the real data the conditioned trees lost nothing on average | Major | Correct and now prominent. The 2005-2008 pair, where other variables explain little of the change, gives a real example of loss: {{real:pair=assay&cell=cart_res_cond&stat=p90/bias|s3}} ({{real:pair=assay&cell=cart_res_cond&stat=p90/bias_lo|s3}} to {{real:pair=assay&cell=cart_res_cond&stat=p90/bias_hi|s3}}) of {{real:pair=assay&cell=real&stat=p90/real|f3}} points |
| 3 | Statistician | The primary ratio above 1 is mostly the cost of sampling twice, not model failure | Major | Shown by a post hoc analysis with no model ({{real:pair=primary&cell=ideal2&stat=p90/ratio|f2}}) and stated in Results and Discussion. The user of one file still bears the error |
| 4 | Statistician | The result depends on training from a weighted draw; weighted fitting gives about 1 | Major | Reported in Table 1 and limitations. The primary version was fixed beforehand and not changed |
| 5 | Methods | Two programming faults were found late. Are there more? | Major | **Cannot be excluded.** Both came to light because a null result was not null. Every cell now gives a mean change near zero without a trend; the main cells were recomputed with separate code; the others were not |
| 6 | Methods | The hypothesis for conditioned trees sat on its threshold and moved with the bootstrap seed | Moderate | Disclosed; more draws used; called unresolved |
| 7 | Data scientist | TVAE and CTGAN at 100 epochs are a straw man | Moderate | Described only, 12 and 8 files, no conclusion about the method, stated in limitations |
| 8 | Data scientist | The forest result (little loss) contradicts the general message | Moderate | The message is conditional ("can shrink"). Its interval does not exclude a loss of {{summary:cond_minus_sep/arf/0.2/ci/0|s2}} at 0.2 points |
| 9 | Survey statistician | The standard error has about 30 degrees of freedom and is held fixed in the intervals | Moderate | Stated in limitations; jackknife agrees ({{validation:design_se/jackknife|f3}} against {{validation:design_se/bootstrap|f3}}) |
| 10 | Survey statistician | Dropping incomplete records breaks the weights | Moderate | Real change with all HbA1c values is {{summary:complete_vs_all|s3}} against {{real:pair=primary&cell=real&stat=p90/real|s3}}. The comparison is between real and synthetic versions of the same records |
| 11 | Clinician | HbA1c hardly changed; why care? | Moderate | It is a test case. A trend that matters clinically would be of the same order as the survey's error, which is the reason to ask |
| 12 | Privacy expert | Separate generators see fewer people and may copy more | Moderate | **Not tested.** Stated as a limitation. The recommendation is to split only the outcome model |
| 13 | Editor | Overlap with P08 in the same portfolio | Minor | P08 studies interval width at one time; no result is shared. Declare it in the cover letter if both are submitted |

**Recommendation:** publishable as a focused methods paper. A second outcome and a wider set of variables would strengthen it most.
=== 10_Supplement/supplement.md
# Supplement

## S1. Primary design, all statistics and pairs of cycles
Trees trained on a weighted draw; 500 files per design. Points for percentiles and mean; percentage points for the share with HbA1c of 6.5% or more. Relative error is root-mean-square distortion divided by the design standard error.

| Pair | Statistic | Real change (SE) | Unweighted real change | Separate: mean distortion; relative error | Conditioned: mean distortion; relative error |
|---|---|---|---|---|---|
| 2013-14 to 2017-18 | 50th percentile | {{real:pair=primary&cell=real&stat=p50/real|s3}} ({{real:pair=primary&cell=real&stat=p50/se|f3}}) | {{real:pair=primary&cell=real&stat=p50/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=p50/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=p50/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=p50/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=p50/ratio|f2}} |
|  | 75th | {{real:pair=primary&cell=real&stat=p75/real|s3}} ({{real:pair=primary&cell=real&stat=p75/se|f3}}) | {{real:pair=primary&cell=real&stat=p75/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=p75/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=p75/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=p75/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=p75/ratio|f2}} |
|  | 90th | {{real:pair=primary&cell=real&stat=p90/real|s3}} ({{real:pair=primary&cell=real&stat=p90/se|f3}}) | {{real:pair=primary&cell=real&stat=p90/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=p90/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=p90/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio|f2}} |
|  | 95th | {{real:pair=primary&cell=real&stat=p95/real|s3}} ({{real:pair=primary&cell=real&stat=p95/se|f3}}) | {{real:pair=primary&cell=real&stat=p95/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=p95/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=p95/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=p95/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=p95/ratio|f2}} |
|  | Mean | {{real:pair=primary&cell=real&stat=mean/real|s3}} ({{real:pair=primary&cell=real&stat=mean/se|f3}}) | {{real:pair=primary&cell=real&stat=mean/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=mean/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=mean/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=mean/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=mean/ratio|f2}} |
|  | HbA1c >=6.5% | {{real:pair=primary&cell=real&stat=prev65/real|s3}} ({{real:pair=primary&cell=real&stat=prev65/se|f3}}) | {{real:pair=primary&cell=real&stat=prev65/unweighted|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=prev65/bias|s3}}; {{real:pair=primary&cell=cart_res_sep&stat=prev65/ratio|f2}} | {{real:pair=primary&cell=cart_res_cond&stat=prev65/bias|s3}}; {{real:pair=primary&cell=cart_res_cond&stat=prev65/ratio|f2}} |
| 2013-14 to 2015-16 | 50th percentile | {{real:pair=early&cell=real&stat=p50/real|s3}} ({{real:pair=early&cell=real&stat=p50/se|f3}}) | {{real:pair=early&cell=real&stat=p50/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=p50/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=p50/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=p50/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=p50/ratio|f2}} |
|  | 75th | {{real:pair=early&cell=real&stat=p75/real|s3}} ({{real:pair=early&cell=real&stat=p75/se|f3}}) | {{real:pair=early&cell=real&stat=p75/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=p75/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=p75/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=p75/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=p75/ratio|f2}} |
|  | 90th | {{real:pair=early&cell=real&stat=p90/real|s3}} ({{real:pair=early&cell=real&stat=p90/se|f3}}) | {{real:pair=early&cell=real&stat=p90/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=p90/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=p90/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=p90/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=p90/ratio|f2}} |
|  | 95th | {{real:pair=early&cell=real&stat=p95/real|s3}} ({{real:pair=early&cell=real&stat=p95/se|f3}}) | {{real:pair=early&cell=real&stat=p95/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=p95/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=p95/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=p95/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=p95/ratio|f2}} |
|  | Mean | {{real:pair=early&cell=real&stat=mean/real|s3}} ({{real:pair=early&cell=real&stat=mean/se|f3}}) | {{real:pair=early&cell=real&stat=mean/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=mean/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=mean/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=mean/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=mean/ratio|f2}} |
|  | HbA1c >=6.5% | {{real:pair=early&cell=real&stat=prev65/real|s3}} ({{real:pair=early&cell=real&stat=prev65/se|f3}}) | {{real:pair=early&cell=real&stat=prev65/unweighted|s3}} | {{real:pair=early&cell=cart_res_sep&stat=prev65/bias|s3}}; {{real:pair=early&cell=cart_res_sep&stat=prev65/ratio|f2}} | {{real:pair=early&cell=cart_res_cond&stat=prev65/bias|s3}}; {{real:pair=early&cell=cart_res_cond&stat=prev65/ratio|f2}} |
| 2015-16 to 2017-18 | 50th percentile | {{real:pair=late&cell=real&stat=p50/real|s3}} ({{real:pair=late&cell=real&stat=p50/se|f3}}) | {{real:pair=late&cell=real&stat=p50/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=p50/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=p50/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=p50/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=p50/ratio|f2}} |
|  | 75th | {{real:pair=late&cell=real&stat=p75/real|s3}} ({{real:pair=late&cell=real&stat=p75/se|f3}}) | {{real:pair=late&cell=real&stat=p75/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=p75/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=p75/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=p75/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=p75/ratio|f2}} |
|  | 90th | {{real:pair=late&cell=real&stat=p90/real|s3}} ({{real:pair=late&cell=real&stat=p90/se|f3}}) | {{real:pair=late&cell=real&stat=p90/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=p90/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=p90/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=p90/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=p90/ratio|f2}} |
|  | 95th | {{real:pair=late&cell=real&stat=p95/real|s3}} ({{real:pair=late&cell=real&stat=p95/se|f3}}) | {{real:pair=late&cell=real&stat=p95/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=p95/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=p95/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=p95/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=p95/ratio|f2}} |
|  | Mean | {{real:pair=late&cell=real&stat=mean/real|s3}} ({{real:pair=late&cell=real&stat=mean/se|f3}}) | {{real:pair=late&cell=real&stat=mean/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=mean/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=mean/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=mean/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=mean/ratio|f2}} |
|  | HbA1c >=6.5% | {{real:pair=late&cell=real&stat=prev65/real|s3}} ({{real:pair=late&cell=real&stat=prev65/se|f3}}) | {{real:pair=late&cell=real&stat=prev65/unweighted|s3}} | {{real:pair=late&cell=cart_res_sep&stat=prev65/bias|s3}}; {{real:pair=late&cell=cart_res_sep&stat=prev65/ratio|f2}} | {{real:pair=late&cell=cart_res_cond&stat=prev65/bias|s3}}; {{real:pair=late&cell=cart_res_cond&stat=prev65/ratio|f2}} |
| 2005-06 to 2007-08 | 50th percentile | {{real:pair=assay&cell=real&stat=p50/real|s3}} ({{real:pair=assay&cell=real&stat=p50/se|f3}}) | {{real:pair=assay&cell=real&stat=p50/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=p50/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=p50/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=p50/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=p50/ratio|f2}} |
|  | 75th | {{real:pair=assay&cell=real&stat=p75/real|s3}} ({{real:pair=assay&cell=real&stat=p75/se|f3}}) | {{real:pair=assay&cell=real&stat=p75/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=p75/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=p75/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=p75/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=p75/ratio|f2}} |
|  | 90th | {{real:pair=assay&cell=real&stat=p90/real|s3}} ({{real:pair=assay&cell=real&stat=p90/se|f3}}) | {{real:pair=assay&cell=real&stat=p90/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=p90/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=p90/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=p90/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=p90/ratio|f2}} |
|  | 95th | {{real:pair=assay&cell=real&stat=p95/real|s3}} ({{real:pair=assay&cell=real&stat=p95/se|f3}}) | {{real:pair=assay&cell=real&stat=p95/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=p95/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=p95/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=p95/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=p95/ratio|f2}} |
|  | Mean | {{real:pair=assay&cell=real&stat=mean/real|s3}} ({{real:pair=assay&cell=real&stat=mean/se|f3}}) | {{real:pair=assay&cell=real&stat=mean/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=mean/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=mean/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=mean/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=mean/ratio|f2}} |
|  | HbA1c >=6.5% | {{real:pair=assay&cell=real&stat=prev65/real|s3}} ({{real:pair=assay&cell=real&stat=prev65/se|f3}}) | {{real:pair=assay&cell=real&stat=prev65/unweighted|s3}} | {{real:pair=assay&cell=cart_res_sep&stat=prev65/bias|s3}}; {{real:pair=assay&cell=cart_res_sep&stat=prev65/ratio|f2}} | {{real:pair=assay&cell=cart_res_cond&stat=prev65/bias|s3}}; {{real:pair=assay&cell=cart_res_cond&stat=prev65/ratio|f2}} |

## S2. Error against the known population change
Root-mean-square error in points for the 90th percentile; one synthetic file of the original size.

| Data | No trend | 0.1 | 0.2 | 0.4 |
|---|---|---|---|---|
| Real sample | {{known:cell=cart_res_sep&stat=p90&delta=0/rmse_real|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.1/rmse_real|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.2/rmse_real|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.4/rmse_real|f3}} |
| Trees, weighted draw (primary), separate | {{known:cell=cart_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weighted draw (primary), conditioned | {{known:cell=cart_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weighted fit, separate | {{known:cell=cart_fit_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_fit_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_fit_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_fit_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weighted fit, conditioned | {{known:cell=cart_fit_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_fit_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_fit_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_fit_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weight synthesized, separate | {{known:cell=cart_col_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_col_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_col_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_col_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weight synthesized, conditioned | {{known:cell=cart_col_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_col_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_col_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_col_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weights ignored, separate | {{known:cell=cart_ign_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_ign_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_ign_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_ign_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, weights ignored, conditioned | {{known:cell=cart_ign_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cart_ign_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cart_ign_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cart_ign_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, minimum leaf 20, separate | {{known:cell=leaf20_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=leaf20_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=leaf20_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=leaf20_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, minimum leaf 20, conditioned | {{known:cell=leaf20_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=leaf20_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=leaf20_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=leaf20_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, minimum leaf 50, separate | {{known:cell=leaf50_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=leaf50_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=leaf50_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=leaf50_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, minimum leaf 50, conditioned | {{known:cell=leaf50_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=leaf50_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=leaf50_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, HbA1c first, separate | {{known:cell=early_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=early_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=early_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=early_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, HbA1c first, conditioned | {{known:cell=early_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=early_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=early_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=early_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Trees, HbA1c split by cycle, conditioned | {{known:cell=cartout_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=cartout_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=cartout_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=cartout_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Adversarial forest, separate | {{known:cell=arf_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=arf_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=arf_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=arf_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Adversarial forest, conditioned | {{known:cell=arf_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=arf_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=arf_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=arf_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |
| Gaussian copula, separate | {{known:cell=copula_res_sep&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=copula_res_sep&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=copula_res_sep&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=copula_res_sep&stat=p90&delta=0.4/rmse_release|f3}} |
| Gaussian copula, conditioned | {{known:cell=copula_res_cond&stat=p90&delta=0/rmse_release|f3}} | {{known:cell=copula_res_cond&stat=p90&delta=0.1/rmse_release|f3}} | {{known:cell=copula_res_cond&stat=p90&delta=0.2/rmse_release|f3}} | {{known:cell=copula_res_cond&stat=p90&delta=0.4/rmse_release|f3}} |

## S3. Transmission of a 0.2-point trend at the 90th percentile, all variants and statistics
Share (95% interval). The trend also moves the other statistics; the median does not move.

| Generator | 75th | 90th | 95th | Mean | HbA1c >=6.5% |
|---|---|---|---|---|---|
| Trees, weighted draw (primary), separate | {{known:cell=cart_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weighted draw (primary), conditioned | {{known:cell=cart_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weighted fit, separate | {{known:cell=cart_fit_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weighted fit, conditioned | {{known:cell=cart_fit_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weight synthesized, separate | {{known:cell=cart_col_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_col_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_col_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_col_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_col_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_col_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weight synthesized, conditioned | {{known:cell=cart_col_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_col_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_col_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_col_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_col_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_col_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_col_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_col_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weights ignored, separate | {{known:cell=cart_ign_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_ign_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_ign_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_ign_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_ign_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_ign_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, weights ignored, conditioned | {{known:cell=cart_ign_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cart_ign_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_ign_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cart_ign_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cart_ign_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_ign_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cart_ign_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cart_ign_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, minimum leaf 20, separate | {{known:cell=leaf20_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, minimum leaf 20, conditioned | {{known:cell=leaf20_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf20_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=leaf20_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=leaf20_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, minimum leaf 50, separate | {{known:cell=leaf50_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, minimum leaf 50, conditioned | {{known:cell=leaf50_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, HbA1c first, separate | {{known:cell=early_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=early_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=early_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=early_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=early_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=early_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, HbA1c first, conditioned | {{known:cell=early_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=early_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Trees, HbA1c split by cycle, conditioned | {{known:cell=cartout_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Adversarial forest, separate | {{known:cell=arf_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Adversarial forest, conditioned | {{known:cell=arf_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Gaussian copula, separate | {{known:cell=copula_res_sep&stat=p75&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=p95&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=mean&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=prev65&delta=0.2/trans_hi|f2}}) |
| Gaussian copula, conditioned | {{known:cell=copula_res_cond&stat=p75&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=p75&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p75&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=p95&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=p95&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p95&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=mean&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=mean&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=mean&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=prev65&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=prev65&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=prev65&delta=0.2/trans_hi|f2}}) |

## S4. Fidelity measures
50 files with a 0.2-point trend, against an independent weighted draw of the real records. KS = Kolmogorov-Smirnov distance.

| Generator | Mean KS | Largest KS | KS HbA1c | KS HbA1c within cycle | Mean correlation difference | AUC real v synthetic | Mean synthetic change |
|---|---|---|---|---|---|---|---|
| Ideal: weighted random draw | {{diagnostics:cell=ideal/ks_mean|f3}} | {{diagnostics:cell=ideal/ks_max|f3}} | {{diagnostics:cell=ideal/ks_a1c|f3}} | {{diagnostics:cell=ideal/ks_a1c_within|f3}} | {{diagnostics:cell=ideal/corr_mean|f3}} | {{diagnostics:cell=ideal/auc|f3}} | {{diagnostics:cell=ideal/syn|f3}} |
| Trees, weighted draw (primary), separate | {{diagnostics:cell=cart_res_sep/ks_mean|f3}} | {{diagnostics:cell=cart_res_sep/ks_max|f3}} | {{diagnostics:cell=cart_res_sep/ks_a1c|f3}} | {{diagnostics:cell=cart_res_sep/ks_a1c_within|f3}} | {{diagnostics:cell=cart_res_sep/corr_mean|f3}} | {{diagnostics:cell=cart_res_sep/auc|f3}} | {{diagnostics:cell=cart_res_sep/syn|f3}} |
| Trees, weighted draw (primary), conditioned | {{diagnostics:cell=cart_res_cond/ks_mean|f3}} | {{diagnostics:cell=cart_res_cond/ks_max|f3}} | {{diagnostics:cell=cart_res_cond/ks_a1c|f3}} | {{diagnostics:cell=cart_res_cond/ks_a1c_within|f3}} | {{diagnostics:cell=cart_res_cond/corr_mean|f3}} | {{diagnostics:cell=cart_res_cond/auc|f3}} | {{diagnostics:cell=cart_res_cond/syn|f3}} |
| Adversarial forest, separate | {{diagnostics:cell=arf_res_sep/ks_mean|f3}} | {{diagnostics:cell=arf_res_sep/ks_max|f3}} | {{diagnostics:cell=arf_res_sep/ks_a1c|f3}} | {{diagnostics:cell=arf_res_sep/ks_a1c_within|f3}} | {{diagnostics:cell=arf_res_sep/corr_mean|f3}} | {{diagnostics:cell=arf_res_sep/auc|f3}} | {{diagnostics:cell=arf_res_sep/syn|f3}} |
| Adversarial forest, conditioned | {{diagnostics:cell=arf_res_cond/ks_mean|f3}} | {{diagnostics:cell=arf_res_cond/ks_max|f3}} | {{diagnostics:cell=arf_res_cond/ks_a1c|f3}} | {{diagnostics:cell=arf_res_cond/ks_a1c_within|f3}} | {{diagnostics:cell=arf_res_cond/corr_mean|f3}} | {{diagnostics:cell=arf_res_cond/auc|f3}} | {{diagnostics:cell=arf_res_cond/syn|f3}} |
| Gaussian copula, separate | {{diagnostics:cell=copula_res_sep/ks_mean|f3}} | {{diagnostics:cell=copula_res_sep/ks_max|f3}} | {{diagnostics:cell=copula_res_sep/ks_a1c|f3}} | {{diagnostics:cell=copula_res_sep/ks_a1c_within|f3}} | {{diagnostics:cell=copula_res_sep/corr_mean|f3}} | {{diagnostics:cell=copula_res_sep/auc|f3}} | {{diagnostics:cell=copula_res_sep/syn|f3}} |
| Gaussian copula, conditioned | {{diagnostics:cell=copula_res_cond/ks_mean|f3}} | {{diagnostics:cell=copula_res_cond/ks_max|f3}} | {{diagnostics:cell=copula_res_cond/ks_a1c|f3}} | {{diagnostics:cell=copula_res_cond/ks_a1c_within|f3}} | {{diagnostics:cell=copula_res_cond/corr_mean|f3}} | {{diagnostics:cell=copula_res_cond/auc|f3}} | {{diagnostics:cell=copula_res_cond/syn|f3}} |

## S5. Whole-process bootstrap
200 bootstrap replicates of the survey, generators refitted each time, synthetic files five times the original size. The slope of the synthetic on the real change was {{summary:boot_cart_res_sep/slope|f2}} ({{summary:boot_cart_res_sep/slope_ci|f2}}) for separate and {{summary:boot_cart_res_cond/slope|f2}} ({{summary:boot_cart_res_cond/slope_ci|f2}}) for conditioned trees. So conditioned trees also shrink chance variation between samples. Mean distortion was {{summary:boot_cart_res_sep/distortion|s3}} (95% of replicates {{summary:boot_cart_res_sep/distortion_ci|s3}}) and {{summary:boot_cart_res_cond/distortion|s3}} ({{summary:boot_cart_res_cond/distortion_ci|s3}}).

## S6. Share of the real change carried without telling the HbA1c model the cycle (post hoc)

| Statistic | 2013-14 to 2017-18: change carried (real) | Share | 2005-06 to 2007-08: change carried (real) | Share |
|---|---|---|---|---|
| 50th percentile | {{summary:carried/primary/p50/change|s3}} ({{summary:carried/primary/p50/real|s3}}) | {{summary:carried/primary/p50/share|p0}}% | {{summary:carried/assay/p50/change|s3}} ({{summary:carried/assay/p50/real|s3}}) | {{summary:carried/assay/p50/share|p0}}% |
| 75th | {{summary:carried/primary/p75/change|s3}} ({{summary:carried/primary/p75/real|s3}}) | {{summary:carried/primary/p75/share|p0}}% | {{summary:carried/assay/p75/change|s3}} ({{summary:carried/assay/p75/real|s3}}) | {{summary:carried/assay/p75/share|p0}}% |
| 90th | {{summary:carried/primary/p90/change|s3}} ({{summary:carried/primary/p90/real|s3}}) | {{summary:carried/primary/p90/share|p0}}% | {{summary:carried/assay/p90/change|s3}} ({{summary:carried/assay/p90/real|s3}}) | {{summary:carried/assay/p90/share|p0}}% |
| 95th | {{summary:carried/primary/p95/change|s3}} ({{summary:carried/primary/p95/real|s3}}) | {{summary:carried/primary/p95/share|p0}}% | {{summary:carried/assay/p95/change|s3}} ({{summary:carried/assay/p95/real|s3}}) | {{summary:carried/assay/p95/share|p0}}% |
| Mean | {{summary:carried/primary/mean/change|s3}} ({{summary:carried/primary/mean/real|s3}}) | {{summary:carried/primary/mean/share|p0}}% | {{summary:carried/assay/mean/change|s3}} ({{summary:carried/assay/mean/real|s3}}) | {{summary:carried/assay/mean/share|p0}}% |
| HbA1c >=6.5% | {{summary:carried/primary/prev65/change|s3}} ({{summary:carried/primary/prev65/real|s3}}) | {{summary:carried/primary/prev65/share|p0}}% | {{summary:carried/assay/prev65/change|s3}} ({{summary:carried/assay/prev65/real|s3}}) | {{summary:carried/assay/prev65/share|p0}}% |

## S7. Weighted and unweighted samples

| Weighted % (unweighted %) | 2005-06 | 2007-08 | 2013-14 | 2015-16 | 2017-18 |
|---|---|---|---|---|---|
| Mexican American | {{flow:D/race/1|p1}} ({{flow:D/race_unweighted/1|p1}}) | {{flow:E/race/1|p1}} ({{flow:E/race_unweighted/1|p1}}) | {{flow:H/race/1|p1}} ({{flow:H/race_unweighted/1|p1}}) | {{flow:I/race/1|p1}} ({{flow:I/race_unweighted/1|p1}}) | {{flow:J/race/1|p1}} ({{flow:J/race_unweighted/1|p1}}) |
| Other Hispanic | {{flow:D/race/2|p1}} ({{flow:D/race_unweighted/2|p1}}) | {{flow:E/race/2|p1}} ({{flow:E/race_unweighted/2|p1}}) | {{flow:H/race/2|p1}} ({{flow:H/race_unweighted/2|p1}}) | {{flow:I/race/2|p1}} ({{flow:I/race_unweighted/2|p1}}) | {{flow:J/race/2|p1}} ({{flow:J/race_unweighted/2|p1}}) |
| Non-Hispanic White | {{flow:D/race/3|p1}} ({{flow:D/race_unweighted/3|p1}}) | {{flow:E/race/3|p1}} ({{flow:E/race_unweighted/3|p1}}) | {{flow:H/race/3|p1}} ({{flow:H/race_unweighted/3|p1}}) | {{flow:I/race/3|p1}} ({{flow:I/race_unweighted/3|p1}}) | {{flow:J/race/3|p1}} ({{flow:J/race_unweighted/3|p1}}) |
| Non-Hispanic Black | {{flow:D/race/4|p1}} ({{flow:D/race_unweighted/4|p1}}) | {{flow:E/race/4|p1}} ({{flow:E/race_unweighted/4|p1}}) | {{flow:H/race/4|p1}} ({{flow:H/race_unweighted/4|p1}}) | {{flow:I/race/4|p1}} ({{flow:I/race_unweighted/4|p1}}) | {{flow:J/race/4|p1}} ({{flow:J/race_unweighted/4|p1}}) |
| Other, including Asian | {{flow:D/race/5|p1}} ({{flow:D/race_unweighted/5|p1}}) | {{flow:E/race/5|p1}} ({{flow:E/race_unweighted/5|p1}}) | {{flow:H/race/5|p1}} ({{flow:H/race_unweighted/5|p1}}) | {{flow:I/race/5|p1}} ({{flow:I/race_unweighted/5|p1}}) | {{flow:J/race/5|p1}} ({{flow:J/race_unweighted/5|p1}}) |
| 90th percentile of HbA1c, % | {{flow:D/weighted/p90|f2}} ({{flow:D/unweighted/p90|f2}}) | {{flow:E/weighted/p90|f2}} ({{flow:E/unweighted/p90|f2}}) | {{flow:H/weighted/p90|f2}} ({{flow:H/unweighted/p90|f2}}) | {{flow:I/weighted/p90|f2}} ({{flow:I/unweighted/p90|f2}}) | {{flow:J/weighted/p90|f2}} ({{flow:J/unweighted/p90|f2}}) |
| Diagnosed diabetes, weighted | {{flow:D/desc/dxdm|p1}} | {{flow:E/desc/dxdm|p1}} | {{flow:H/desc/dxdm|p1}} | {{flow:I/desc/dxdm|p1}} | {{flow:J/desc/dxdm|p1}} |
| Mean body mass index, weighted | {{flow:D/desc/bmi|f1}} | {{flow:E/desc/bmi|f1}} | {{flow:H/desc/bmi|f1}} | {{flow:I/desc/bmi|f1}} | {{flow:J/desc/bmi|f1}} |
=== 11_Submission/cover_letter.md
[DATE]

Dear Editor,

Please consider the manuscript "Do synthetic health surveys keep changes over time? A known-trend experiment with NHANES".

Synthetic copies of health surveys are usually judged by how closely they resemble the original. We asked whether they keep the change between survey rounds, which is a main reason for repeating a survey. One synthetic copy added {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} times the survey's own standard error to a modest real change. When we imposed a known trend on real records, trees trained separately by survey round kept it, and trees given the round as an ordinary column kept {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|p0}}% of a 0.2-point trend. Usual fidelity measures did not show the difference. A small change to the generator repaired it.

The study used public data and followed an internal protocol that was version-controlled but not publicly registered. An AI system did much of the work, as described in the manuscript.

[AUTHOR TO CONFIRM: the work is original, is not under consideration elsewhere, and any related manuscripts (including one on confidence intervals from enlarged synthetic data) are disclosed.]

Sincerely,

Naman Baraya
Washington University School of Medicine in St. Louis
=== 11_Submission/reporting_checklist.md
# Reporting checklist
No official checklist fits exactly. Items are adapted from STROBE (survey data) and from guidance on simulation studies (aims, data, estimands, methods, performance). The author should complete the official form the journal asks for.

| Item | Where |
|---|---|
| Aim and prespecified primary outcome | Introduction; Methods, "Real cycles" |
| Data source, eligibility, numbers | Methods, "Data and choice of cycles"; DATA_PROVENANCE.md |
| Variables and measurement comparability | Methods; PROTOCOL.md |
| Survey weights, strata, sampling units | Methods, "Estimand and sampling error" |
| Missing data | Methods; Limitations |
| Data-generating mechanism for the known trend | Methods, "Known-trend experiment"; STATISTICAL_ANALYSIS_PLAN.md |
| Methods compared, software settings | Methods, "Generators"; `04_Code/lib.py` |
| Number of repetitions and Monte Carlo error | Methods; Tables 1 and 2 |
| Deviations and post hoc analyses | PROTOCOL.md; Methods |
| All results, including those against the hypotheses | Results; Supplement |
| Limitations, generalisability | Discussion |
| Funding, interests, ethics | [AUTHOR TO CONFIRM] |
| AI use | "Use of artificial intelligence" |
