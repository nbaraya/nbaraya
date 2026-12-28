=== README.md
# P05. Glucose forecasts after a sensor outage
Hides stretches of complete glucose recordings, brings the sensor "back", and compares ways of handling the gap, charging a strategy for the forecasts it does not give.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Protocol:** `02_Protocol/PROTOCOL_v1.0.md` (locked text), `PROTOCOL.md` (same text plus deviations)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | PubMed, Crossref, arXiv and web searches; closest papers compared, mostly from abstracts |
| Protocol | v1.0 written before test-participant errors were computed, by the project's own record only. **It was not in git before the results existed**, so the order cannot be confirmed independently |
| Analysis | Complete |
| Verification | Second program by the same AI system; {{known:cases|i}} constructed tests. **No human verification** |
| Manuscript | Drafted |
| Open | Author review and statements, public code link, target journal's current rules; replication in a large type 1 diabetes data set |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: PROCEED, as a short methods paper.**

**Already known.** Missing readings distort summary metrics (Akturk 2022; Cichosz 2025). Imputation of glucose has been compared many times, and interpolation is known to be hard to beat in stable periods (2026 preprints). Imputation methods have been compared for 30-minute prediction (Jeon 2019).

**Apparently not reported.** Forecast error by time since reconnection; the difference between filling a gap during the outage and re-filling it afterwards; a comparison that charges for missing forecasts.

**How strong.** Moderate. The main result is easy to explain once seen, and the numerical differences are small. The most useful parts are the scoring rule and the reversal it causes. A reviewer may call the result expected.

**Limits of the search.** PubMed, Crossref, arXiv and general web search on 2026-12-28. Embase, IEEE Xplore full text, patents and device documentation were not searched systematically. Most papers were read as abstracts only.
=== DATA_PROVENANCE.md
# Data provenance
| Data set | Source | Licence | Used |
|---|---|---|---|
| Hall 2018 | PLoS Biology, S1 Data, 10.1371/journal.pbio.2005143.s010 | CC BY 4.0 | 57 people, Dexcom G4 |
| Colás 2019 | PLoS One, S1 File, 10.1371/journal.pone.0225817.s001 | CC BY | 208 people, iPro |
| BIG IDEAs 1.1.2 | PhysioNet open bucket, `Dexcom_*.csv` only | ODC-By 1.0 | 16 people, Dexcom G6 |
| D1NAMO | Zenodo 5651217, `glucose.csv` of the diabetes subset only | CC BY-SA 4.0 | 9 people with type 1 diabetes |

Retrieved 2026-12-28 without account, key or agreement. BIG IDEAs files matched the published SHA-256 sums. Hashes of all files: `03_Data/snapshot_manifest.json`.

**Not used**
- Weinstock (public.jaeb.org): download asks for name, email and acceptance of terms. Not accepted on the author's behalf.
- CGMacros (PhysioNet, CC BY-NC-SA 4.0): glucose was interpolated to one minute before release, so real gaps are hidden and interpolation would be favored.

**Processing.** Colás files hold clock time only; a day was added whenever the clock went back. D1NAMO finger-stick rows were dropped and mmol/L multiplied by 18.018. "Low" and "High" were set to 40 and 400 mg/dL. Raw recordings are not in this folder.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly registered; not in git before the results.

- **Unit:** the participant; episodes averaged within participant.
- **Primary outcome:** excess absolute error integrated over two hours after reconnection, mg/dL·h.
- **Primary setting:** 60-minute outage, 30-minute forecast, 60-minute window, gradient boosting, all test participants.
- **Primary contrast:** interpolation minus waiting.
- **Missing forecast:** scored as if the current reading were the forecast. Also reported: issued forecasts only; break-even charge.
- **Interval:** bootstrap of participants within data set, 4,000 samples.
- **Multiplicity:** one primary contrast; the rest is descriptive, with no hypothesis tests.
- **Post hoc:** listed in Addendum 1 of `PROTOCOL.md`.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
`RAW` and `WORK` choose the folders for downloads and intermediate files. Finished parts are saved and skipped on a second run. One thread, about 15 minutes.

| Script | Produces |
|---|---|
| 01_download.py | Raw files and manifest |
| 02_prepare.py (frozen) | Segments, split, data_summary.json |
| outage.py, 03_run.py (frozen) | Models and errors by participant |
| 04_analyse.py (frozen) | results.json, summary.csv |
| 05_natural.py (frozen) | natural.json |
| 06_posthoc.py, 08_extras.py | posthoc.json and small derived numbers |
| 07_figures.py | Figures 1 to 3 |
| ../06_Validation/independent.py, known_answers.py | independent.json, known.json |

`run_all.sh` was run in a separate copy of this folder from the downloaded raw files, with models refitted from the start. Every computed result file in `05_Results` was identical. The download was not repeated, and the lock file is a record, not an output of the script. The development run on training participants is not part of `run_all.sh`.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system that did the study wrote the second program. This is not verification by a second person, and none exists.

**Second program**, written from the protocol without importing the study code, from the raw files

| | Study | Second program |
|---|---|---|
| Participants | {{results:primary/participants|i}} | {{independent:participants|i}} |
| Outages | {{results:primary/episodes|i}} | {{independent:episodes|i}} |
| Error with complete data | {{results:primary/reference_mae/est|f4}} | {{independent:reference_mae|f4}} |
| Interpolation | {{results:primary/arms/interp/integrated/est|f4}} | {{independent:interpolation/est|f4}} |
| Forward fill | {{results:primary/arms/ffill/integrated/est|f4}} | {{independent:forward_fill/est|f4}} |
| Waiting | {{results:primary/arms/wait/integrated/est|f4}} | {{independent:wait/est|f4}} |
| Interpolation minus waiting | {{results:primary/arms/interp/minus_wait/est|s4}} ({{results:primary/arms/interp/minus_wait/ci|s2}}) | {{independent:interpolation_minus_wait/est|s4}} ({{independent:interpolation_minus_wait/ci|s2}}) |

**Shared pieces.** The same boosting library with the same settings. The author of both programs is the same AI system, which knew the first result.

**Constructed tests:** {{known:passed|i}} of {{known:cases|i}} pass. They cover constant glucose, straight-line glucose, changes to hidden readings, changes to later readings, and a strategy built to cheat. On the first run three failed because the expected answers were wrong; those expectations were corrected and the study code was not touched.

**Order of protocol and results.** The lock file gives 2026-12-28T02:41:52Z, before the test run began. This is the project's own record. The protocol was not in git before the results existed, so version control does not show that it came first.

**Not checked independently:** Gaussian process, indicators, retraining, submodels, ridge, other horizons and durations, rapid change, real gaps, figures.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] **Protocol timing.** The protocol was locked at 02:41 UTC on 2026-12-28 according to the project's own file. It was not in git before the results existed. Do not write that version control, registration or any outside record shows that it came first. The Methods say this plainly; keep that wording.
- [ ] Decide whether you agree with scoring a missing forecast as the current reading. The main conclusion depends on it. Be ready to defend it.
- [ ] Read the manuscript in full and `04_Code/outage.py` in outline. Be able to explain why interpolation uses no future data after reconnection.
- [ ] Read Jeon 2019 in full (abstract only was read here). It is the closest forecasting paper.
- [ ] Repeat the literature search in at least one more database, such as Embase or IEEE Xplore.
- [ ] Ask someone who treats type 1 diabetes whether a difference of this size matters. The draft says it is small.
- [ ] Consider requesting a large type 1 diabetes data set yourself (for example Weinstock/JAEB, which needs your name, email and agreement) and rerunning the code.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI.
- [ ] Check the Dexcom statement on filling in missed readings on the day of submission.
- [ ] Complete funding, interests, contributions, ethics determination, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** When a glucose sensor drops out and comes back, how long are the app's predictions worse than usual, and should the app predict at once or wait?
2. **Why it matters.** Gaps are common. Waiting looks careful but leaves the person without a prediction.
3. **What was known.** Many papers rebuild missing glucose values. We found none that followed prediction error after the sensor returns or counted missing predictions as a loss.
4. **What is new.** That count, and the finding that it reverses the ranking.
5. **Data.** Four open data sets; {{data_summary:train_n|i}} people for training, {{results:primary/participants|i}} others in the main analysis. Only {{results:ds_d1namo/participants|i}} came from the type 1 diabetes data set.
6. **Analyses.** Readings were hidden, then returned. Each strategy was compared with the same model given the hidden readings.
7. **Why these.** Hiding real readings gives a true answer to compare with.
8. **Findings.** Drawing a straight line across the gap once the sensor returned cost {{results:primary/arms/interp/integrated/est|f2}} mg/dL·h of extra error over two hours; carrying the old value forward {{results:primary/arms/ffill/integrated/est|f2}}; waiting {{results:primary/arms/wait/integrated/est|f2}}. With the straight line, predictions were nearly normal from the second new reading.
9. **Main limitations.** Small differences, few people with diabetes, no insulin or meal data, no clinical outcome.
10. **What could invalidate it.** A different view of what a missing prediction costs, or different behavior in type 1 diabetes. After real gaps, errors stayed somewhat above usual for two hours.
11. **Independently reproduced.** The main result, by a second program from the same AI system. Not by a person.
12. **You must verify.** The scoring rule, the closest paper, and the statement on protocol timing: it was **not** in version control before the results.
13. **Where to submit.** Suggested order: Journal of Diabetes Science and Technology; Diabetes Technology & Therapeutics; JMIR Diabetes. Scope and rules were not checked.
14. **Fees.** Not checked. Confirm on each journal's site.
15. **Expect these objections.** "The result is obvious." "These people do not have diabetes." "Half a milligram does not matter." Answers are in `12_Peer_Review/internal_review.md`.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Diabetologist | Few participants have type 1 diabetes | Major | **Unresolved.** Stated in the abstract, limitations and conclusion. D1NAMO alone: {{results:ds_d1namo/arms/interp/minus_wait/est|s2}} ({{results:ds_d1namo/arms/interp/minus_wait/ci|s2}}), n={{results:ds_d1namo/participants|i}} |
| 2 | Statistician | The scoring rule for silence decides the result | Major | Agreed and made explicit. Rule fixed in the protocol; ranking without it and break-even charge reported |
| 3 | Clinician | About 0.5 mg/dL is not clinically important | Major | Agreed; stated in results, discussion and abstract. The point is availability, not accuracy |
| 4 | Editor | Was the protocol really first? | Major | **Cannot be shown independently.** Not in git before the results; stated in Methods, limitations and checklist |
| 5 | Methods | With a 60-minute window, error must recover by 55 minutes | Moderate | Stated in Methods. Windows of 30 and 120 minutes tested in ridge; interpolation recovered in 5 minutes in both |
| 6 | Methods | Waiting for a full window is a straw man | Moderate | Holding back 0 to 11 forecasts was tested *post hoc*: holding back one changed little, more was worse |
| 7 | Data scientist | One data set dominates | Moderate | Equal weighting: {{posthoc:primary_contrast_datasets_equal/est|s2}} ({{posthoc:primary_contrast_datasets_equal/ci|s2}}); smallest in Hall, {{results:ds_hall/arms/interp/minus_wait/est|s2}} |
| 8 | Engineer | Many systems fill in missed readings later | Moderate | Stated in Methods; the study concerns readings that are truly lost |
| 9 | Sceptic | Simulated gaps are cleaner than real ones | Major | {{natural:gb_all/gaps|i}} real gaps examined; same direction, wide interval, higher errors. Stated |
| 10 | Data scientist | Larger models could differ | Moderate | Not tested; stated |
| 11 | Sceptic | Developers saw training results first | Moderate | Stated in Methods and protocol |

**Recommendation:** suitable for author review as a short methods paper. Replication in a type 1 diabetes data set would strengthen it more than any further analysis here.
=== 10_Supplement/supplement.md
# Supplement

## S1. Excess error by outage length and horizon, primary model (mg/dL·h)
| Setting | Interpolation | Revised GP | Indicators | Retrained | Online GP | Forward fill | Waiting |
|---|---|---|---|---|---|---|---|
| 15 min, 30-min forecast | {{results:L12_gb_15_30_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_15_30_all/arms/wait/integrated/est|f2}} |
| 30 min, 30-min forecast | {{results:L12_gb_30_30_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_30_30_all/arms/wait/integrated/est|f2}} |
| 60 min, 30-min forecast | {{results:L12_gb_60_30_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_60_30_all/arms/wait/integrated/est|f2}} |
| 120 min, 30-min forecast | {{results:L12_gb_120_30_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_120_30_all/arms/wait/integrated/est|f2}} |
| 15 min, 60-min forecast | {{results:L12_gb_15_60_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_15_60_all/arms/wait/integrated/est|f2}} |
| 30 min, 60-min forecast | {{results:L12_gb_30_60_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_30_60_all/arms/wait/integrated/est|f2}} |
| 60 min, 60-min forecast | {{results:L12_gb_60_60_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_60_60_all/arms/wait/integrated/est|f2}} |
| 120 min, 60-min forecast | {{results:L12_gb_120_60_all/arms/interp/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/indicators/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/retrained/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/gp_online/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/ffill/integrated/est|f2}} | {{results:L12_gb_120_60_all/arms/wait/integrated/est|f2}} |

## S2. Ridge model, 30-minute forecasts
| Setting | Interpolation | Revised GP | Indicators | Retrained | Submodels | Online GP | Forward fill | Waiting |
|---|---|---|---|---|---|---|---|---|
| 15 min outage | {{results:L12_ridge_15_30_all/arms/interp/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/submodels/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_ridge_15_30_all/arms/wait/integrated/est|f2}} |
| 30 min outage | {{results:L12_ridge_30_30_all/arms/interp/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/submodels/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_ridge_30_30_all/arms/wait/integrated/est|f2}} |
| 60 min outage | {{results:L12_ridge_60_30_all/arms/interp/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/submodels/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_ridge_60_30_all/arms/wait/integrated/est|f2}} |
| 120 min outage | {{results:L12_ridge_120_30_all/arms/interp/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/indicators/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/retrained/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/submodels/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/gp_online/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/ffill/integrated/est|f2}} | {{results:L12_ridge_120_30_all/arms/wait/integrated/est|f2}} |
| 60 min, 30-min window | {{results:L6_ridge_60_30_all/arms/interp/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/indicators/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/retrained/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/submodels/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/gp_online/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/ffill/integrated/est|f2}} | {{results:L6_ridge_60_30_all/arms/wait/integrated/est|f2}} |
| 60 min, 120-min window | {{results:L24_ridge_60_30_all/arms/interp/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/gp_revised/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/indicators/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/retrained/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/submodels/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/gp_online/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/ffill/integrated/est|f2}} | {{results:L24_ridge_60_30_all/arms/wait/integrated/est|f2}} |

## S3. Data sets, primary setting
| Data set | People | Outages | Usual error, mg/dL | Interpolation | Forward fill | Waiting | Interpolation minus waiting (95% CI) |
|---|---|---|---|---|---|---|---|
| Hall | {{results:ds_hall/participants|i}} | {{results:ds_hall/episodes|i}} | {{results:ds_hall/reference_mae/est|f1}} | {{results:ds_hall/arms/interp/integrated/est|f2}} | {{results:ds_hall/arms/ffill/integrated/est|f2}} | {{results:ds_hall/arms/wait/integrated/est|f2}} | {{results:ds_hall/arms/interp/minus_wait/est|s2}} ({{results:ds_hall/arms/interp/minus_wait/ci|s2}}) |
| Colás | {{results:ds_colas/participants|i}} | {{results:ds_colas/episodes|i}} | {{results:ds_colas/reference_mae/est|f1}} | {{results:ds_colas/arms/interp/integrated/est|f2}} | {{results:ds_colas/arms/ffill/integrated/est|f2}} | {{results:ds_colas/arms/wait/integrated/est|f2}} | {{results:ds_colas/arms/interp/minus_wait/est|s2}} ({{results:ds_colas/arms/interp/minus_wait/ci|s2}}) |
| BIG IDEAs | {{results:ds_bigideas/participants|i}} | {{results:ds_bigideas/episodes|i}} | {{results:ds_bigideas/reference_mae/est|f1}} | {{results:ds_bigideas/arms/interp/integrated/est|f2}} | {{results:ds_bigideas/arms/ffill/integrated/est|f2}} | {{results:ds_bigideas/arms/wait/integrated/est|f2}} | {{results:ds_bigideas/arms/interp/minus_wait/est|s2}} ({{results:ds_bigideas/arms/interp/minus_wait/ci|s2}}) |
| D1NAMO | {{results:ds_d1namo/participants|i}} | {{results:ds_d1namo/episodes|i}} | {{results:ds_d1namo/reference_mae/est|f1}} | {{results:ds_d1namo/arms/interp/integrated/est|f2}} | {{results:ds_d1namo/arms/ffill/integrated/est|f2}} | {{results:ds_d1namo/arms/wait/integrated/est|f2}} | {{results:ds_d1namo/arms/interp/minus_wait/est|s2}} ({{results:ds_d1namo/arms/interp/minus_wait/ci|s2}}) |

## S4. Rapid minus steady, added excess within participants (mg/dL·h, 95% CI)
| Outage, minutes | People | Interpolation | Forward fill | Waiting |
|---|---|---|---|---|
| 15 | {{results:rapid_minus_steady/15/participants|i}} | {{results:rapid_minus_steady/15/interp/est|s2}} ({{results:rapid_minus_steady/15/interp/ci|s2}}) | {{results:rapid_minus_steady/15/ffill/est|s2}} ({{results:rapid_minus_steady/15/ffill/ci|s2}}) | {{results:rapid_minus_steady/15/wait/est|s2}} ({{results:rapid_minus_steady/15/wait/ci|s2}}) |
| 30 | {{results:rapid_minus_steady/30/participants|i}} | {{results:rapid_minus_steady/30/interp/est|s2}} ({{results:rapid_minus_steady/30/interp/ci|s2}}) | {{results:rapid_minus_steady/30/ffill/est|s2}} ({{results:rapid_minus_steady/30/ffill/ci|s2}}) | {{results:rapid_minus_steady/30/wait/est|s2}} ({{results:rapid_minus_steady/30/wait/ci|s2}}) |
| 60 | {{results:rapid_minus_steady/60/participants|i}} | {{results:rapid_minus_steady/60/interp/est|s2}} ({{results:rapid_minus_steady/60/interp/ci|s2}}) | {{results:rapid_minus_steady/60/ffill/est|s2}} ({{results:rapid_minus_steady/60/ffill/ci|s2}}) | {{results:rapid_minus_steady/60/wait/est|s2}} ({{results:rapid_minus_steady/60/wait/ci|s2}}) |
| 120 | {{results:rapid_minus_steady/120/participants|i}} | {{results:rapid_minus_steady/120/interp/est|s2}} ({{results:rapid_minus_steady/120/interp/ci|s2}}) | {{results:rapid_minus_steady/120/ffill/est|s2}} ({{results:rapid_minus_steady/120/ffill/ci|s2}}) | {{results:rapid_minus_steady/120/wait/est|s2}} ({{results:rapid_minus_steady/120/wait/ci|s2}}) |

## S5. Holding back the first forecasts, then interpolating (*post hoc*)
| Minutes held back | Excess error, mg/dL·h (95% CI) |
|---|---|
| 0 | {{posthoc:hold_back/0/est|f2}} ({{posthoc:hold_back/0/ci|f2}}) |
| 5 | {{posthoc:hold_back/1/est|f2}} ({{posthoc:hold_back/1/ci|f2}}) |
| 10 | {{posthoc:hold_back/2/est|f2}} ({{posthoc:hold_back/2/ci|f2}}) |
| 15 | {{posthoc:hold_back/3/est|f2}} ({{posthoc:hold_back/3/ci|f2}}) |
| 20 | {{posthoc:hold_back/4/est|f2}} ({{posthoc:hold_back/4/ci|f2}}) |
| 25 | {{posthoc:hold_back/5/est|f2}} ({{posthoc:hold_back/5/ci|f2}}) |
| 30 | {{posthoc:hold_back/6/est|f2}} ({{posthoc:hold_back/6/ci|f2}}) |
| 35 | {{posthoc:hold_back/7/est|f2}} ({{posthoc:hold_back/7/ci|f2}}) |
| 40 | {{posthoc:hold_back/8/est|f2}} ({{posthoc:hold_back/8/ci|f2}}) |
| 45 | {{posthoc:hold_back/9/est|f2}} ({{posthoc:hold_back/9/ci|f2}}) |
| 50 | {{posthoc:hold_back/10/est|f2}} ({{posthoc:hold_back/10/ci|f2}}) |
| 55 | {{posthoc:hold_back/11/est|f2}} ({{posthoc:hold_back/11/ci|f2}}) |

## S6. Root-mean-square version of the primary outcome (mg/dL·h)
| Strategy | Excess (95% CI) |
|---|---|
| Interpolation | {{results:rmse/interp/est|f2}} ({{results:rmse/interp/ci|f2}}) |
| Revised Gaussian process | {{results:rmse/gp_revised/est|f2}} ({{results:rmse/gp_revised/ci|f2}}) |
| Missingness indicators | {{results:rmse/indicators/est|f2}} ({{results:rmse/indicators/ci|f2}}) |
| Retrained with outages | {{results:rmse/retrained/est|f2}} ({{results:rmse/retrained/ci|f2}}) |
| Online Gaussian process | {{results:rmse/gp_online/est|f2}} ({{results:rmse/gp_online/ci|f2}}) |
| Forward fill | {{results:rmse/ffill/est|f2}} ({{results:rmse/ffill/ci|f2}}) |
| Waiting | {{results:rmse/wait/est|f2}} ({{results:rmse/wait/ci|f2}}) |

## S7. Recovery time at other limits, primary setting (minutes)
| Strategy | 5% | 10% (main) | 20% |
|---|---|---|---|
| Interpolation | {{results:primary/arms/interp/recovery_margin5|i}} | {{results:primary/arms/interp/recovery_min/est|i}} | {{results:primary/arms/interp/recovery_margin20|i}} |
| Revised Gaussian process | {{results:primary/arms/gp_revised/recovery_margin5|i}} | {{results:primary/arms/gp_revised/recovery_min/est|i}} | {{results:primary/arms/gp_revised/recovery_margin20|i}} |
| Missingness indicators | {{results:primary/arms/indicators/recovery_margin5|i}} | {{results:primary/arms/indicators/recovery_min/est|i}} | {{results:primary/arms/indicators/recovery_margin20|i}} |
| Retrained with outages | {{results:primary/arms/retrained/recovery_margin5|i}} | {{results:primary/arms/retrained/recovery_min/est|i}} | {{results:primary/arms/retrained/recovery_margin20|i}} |
| Online Gaussian process | {{results:primary/arms/gp_online/recovery_margin5|i}} | {{results:primary/arms/gp_online/recovery_min/est|i}} | {{results:primary/arms/gp_online/recovery_margin20|i}} |
| Forward fill | {{results:primary/arms/ffill/recovery_margin5|i}} | {{results:primary/arms/ffill/recovery_min/est|i}} | {{results:primary/arms/ffill/recovery_margin20|i}} |
| Waiting | {{results:primary/arms/wait/recovery_margin5|i}} | {{results:primary/arms/wait/recovery_min/est|i}} | {{results:primary/arms/wait/recovery_margin20|i}} |

Every setting is in `05_Results/summary.csv`. Gaussian-process covariance (Matérn, smoothness 1.5) was fitted to training participants only.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Glucose forecasts after a sensor outage: how long they stay unreliable, and whether to bridge the gap or wait" as an original research article.

When a glucose sensor reconnects, forecasting software must fill the gap, adapt to it, or stay silent. We hid stretches of complete recordings from four open data sets and measured forecast error in the two hours after the sensor returned, counting a missing forecast as a loss. Drawing a line across the gap after reconnection cost less than waiting for a full window ({{results:primary/arms/interp/minus_wait/est|s2}} mg/dL·h; 95% CI {{results:primary/arms/interp/minus_wait/ci|s2}}). If missing forecasts are ignored, the ranking reverses.

The differences in average error are small, and few participants had diabetes; the manuscript says so. The protocol was internal, was not registered and was not under version control before the results existed. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
No guideline fits this design exactly. Items follow the logic of TRIPOD+AI for prediction model evaluation. The official form has not been completed.

| Item | Where | State |
|---|---|---|
| Data sources, licences, participants | Methods; Table 1 | Done |
| Training and test separated by participant | Methods | Done |
| Predictors, outcome, horizon | Methods | Done |
| Handling of missing data | The subject of the study | Done |
| Model type and choice | Methods | Done |
| Primary outcome and scoring of missing forecasts | Methods | Done |
| Uncertainty by participant | Methods; Results | Done |
| Prespecified and post hoc distinguished | Throughout; protocol addendum | Done |
| Registration | Methods | **None; protocol timing not independently verifiable** |
| Participant characteristics (age, sex) | Not reported | **Open: available for some data sets** |
| Limitations | Discussion | Done |
| Data and code | Statements | Link: author |
