=== README.md
# P13. Monitoring clinical AI when outcomes arrive late
Builds simulated patient streams from real held-out patients and compares ways of detecting a deteriorating risk model when labels are delayed or missing.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `P13_TMP=/scratch/dir sh run_all.sh`
- **Reuse:** `04_Code/simlib.py` (streams and charts); change the delay assumptions at the top of `simulate`
- **Trace a number:** `NUMERICAL_AUDIT.csv`

To change the manuscript, edit the template inside `04_Code/06_manuscript.py`, run it, then run `python ../shared/build_package.py .` from this folder. The supplement section at the end of `package.src.md` is written by the same script.
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Targeted search, not systematic; mostly abstracts |
| Protocol | Committed before any stream was simulated; three post hoc analyses logged |
| Analysis | Complete |
| Verification | Second programs by the same AI system; **no human verification** |
| Manuscript | Drafted |
| Open | Real time-stamped labels would matter most; author's own check; author statements; code link; target journal's current rules |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: MODIFY, then PROCEED.** Two parts of the original question are already answered: using partial follow-up beats waiting (Steiner & Jones 2010, with charts from Biswas 2008 and Gandy 2010), and immature labels look like drift (Yin 2026).

**Not found.** How charts matched on false alarms behave when hospital operations change but the model does not; the effect of delays and missing labels that differ by outcome on calibration charts for risk models; detection time split into evidence time and label cost across volumes.

**Defensible contribution.** (1) The fixed maturity window can fail badly when turnaround slows a little. (2) Greater volume does not reduce label cost. (3) Complete-case charts react to volume. (4) Learning the delay from recent dates did not rescue the CUSUM.

**Do not claim.** That the primary contrast is new, or that the day counts apply to a hospital.

**Search limits.** arXiv, Crossref, PubMed, OpenAlex and web search on 2026-12-28. Embase and Scopus were not searched. One PubMed query (CUSUM and reporting delay) returned nothing and another failed. Longer version: `01_Literature/NOVELTY_ASSESSMENT.md`.
=== DATA_PROVENANCE.md
# Data provenance
| Dataset | Source | Version | Used |
|---|---|---|---|
| Diabetes 130-US hospitals, 1999-2008 | UCI Machine Learning Repository, dataset 296 | file dated 2023-07 | {{results:models/0/diabetes/rows|i}} encounters; {{results:models/0/diabetes/eligible|i}} eligible patients, first encounter each |
| PhysioNet/CinC Challenge 2012, sets a and b | https://physionet-open.s3.amazonaws.com/challenge-2012/1.0.0/ | 1.0.0 | {{results:models/0/icu/eligible|i}} patients |

Hashes and licence notes (to be confirmed by the author) are in `03_Data/DATA_PROVENANCE.md`. Raw data and patient-level predictions are not stored here.

**Record numbers are not dates.** Every date, delay, missing label and deterioration in this study is simulated. The original analysis used a zip from a shared project download; the clean rerun on 2026-12-28 downloaded both datasets again through `run_all.sh` and gave the same results.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `PROTOCOL.md`, committed before any stream was simulated. Internal; not publicly preregistered.

- **Unit:** the simulated stream.
- **Primary outcome:** mean detection time over 365 days, undetected streams counted as 365.
- **Primary contrast:** maturity-window CUSUM minus delay-adjusted CUSUM; readmission model, 30 patients a day, events recorded first, odds ratio 1.5.
- **Smallest difference of interest:** 7 days.
- **Matching:** every limit gives 10% false alarms in 365 days in 4,000 no-change streams (2,000 for the learned-delay charts).
- **Interval:** 1,000 bootstrap resamples of limit-setting and test streams. Simulation error only.
- **Multiplicity:** one primary contrast; the rest is descriptive.
- **Post hoc:** 75-day window, dose of slowing, learned delay. Listed with dates in the protocol.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
P13_TMP=/scratch/dir sh run_all.sh
```
| Script | Produces |
|---|---|
| 01_models.py | Models, held-out pools (temporary), model summaries |
| 02_simulate.py, simlib.py | Streams and charts (temporary) |
| 02b, 02c, 02d | Post hoc analyses: 75-day window, dose of slowing, learned delay |
| 03_analyse.py | results.json, all_scenarios.csv |
| 04_figures.py, 05_tables.py | Figures and detailed tables |
| 06_manuscript.py | Manuscript, supplement, NUMERICAL_AUDIT.csv |
| 06_Validation/*.py | Checks |

Seeds come from scenario names. `run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted, including the downloads and all simulations. Every result value matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system.
=== VALIDATION_REPORT.md
# P13 validation report (2026-12-28)
All checks were written and run by the same AI system that wrote the analysis. This is not a check by a second person.

| Check | Route | Result |
|---|---|---|
| Charts | Patient-by-patient loops written from the protocol, three label processes, same patients | Largest difference below 0.000001 |
| Delay distributions, window lengths | Direct summation | Match (43, 36, 75 days) |
| Simulator | Event rates, mean delays, share never recorded | Match expected values |
| Known answers | No delay makes all strategies equal the oracle; all events, no events; likelihood ratio averages 1 | Pass |
| Broken input | Labels leaked early; inverted predictions | Both change the result |
| Results | Limits, detection times and false-alarm rates recalculated from saved streams | Match |
| Total for `verify.py` | | 37 of 37 pass |
| Learned-delay charts | Separate slow program, same patients | Largest difference below 0.00001 |
| Delay estimator | Recovers the true distribution within 0.004 where the uncorrected version errs by 0.10; unaffected by erasing future labels | Pass |
| Learned-delay table | 18 cells recalculated | Match |
| Every audited number | Reloaded and compared with the text (`audit_check.json`) | Match |

**Complete second simulation.** A separate generator and the slow charts were run on new streams (10 patients a day), using the limits already set.

| Run | Primary contrast in that setting, days (SE) | Main program | z |
|---|---|---|---|
| Seed 2024, 300 streams | 22.2 (1.1) | {{results:main/diabetes|0|10|event_first|step15/contrasts/maturity-adjusted_cusum/estimate|f1}} | 2.5 |
| Seed 7, 1,200 streams | 18.9 (0.6) | {{results:main/diabetes|0|10|event_first|step15/contrasts/maturity-adjusted_cusum/estimate|f1}} | −0.8 |

The first run passed the 3-SE rule but was close enough to need a second, larger run, which agreed. We read the first as chance. Both are reported.

**Not independently checked.** The trained models; the full simulation at 30 patients a day or under operational changes (only charts and summaries were recalculated there); the 75-day and dose analyses beyond shared code; whether the delay assumptions are realistic.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and explain "label cost" and "matched false alarms" without notes.
- [ ] Ask a hospital quality or informatics lead whether the assumed delays are plausible: lag 5 days, 10% of events and 5% of non-events never recorded.
- [ ] Read Steiner & Jones 2010, Gandy 2010 and Yin 2026 in full. Most references were read only as abstracts (`references.json`).
- [ ] Rerun `06_Validation/verify.py`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Check every reference against its DOI or arXiv page. Several are preprints; see whether they have been published.
- [ ] Confirm the licences of both datasets.
- [ ] Consider asking for time-stamped outcome data from one hospital before submission. It is the largest possible improvement.
- [ ] Ask WashU's IRB office whether de-identified public data needs a determination.
- [ ] Complete funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** How long can a failing risk model go unnoticed when outcomes arrive late, and what upsets each way of coping?
2. **Why it matters.** Hospitals judge a model by its outcomes. A readmission is known the day it happens; "no readmission" takes 30 days.
3. **What was known.** Using partial follow-up beats waiting. Unfinished labels can look like drift.
4. **What is new.** We changed hospital operations, not the model, and watched which monitors gave false alarms.
5. **Data.** Real patients and predictions from two public datasets ({{results:models/0/diabetes/eligible|i}} readmission, {{results:models/0/icu/eligible|i}} intensive care). All timing was simulated.
6. **Analyses.** Four ways of handling labels, two chart types, 10% yearly false alarms for each, then deterioration or an operational change.
7. **Why these.** Monitors can only be compared fairly at the same false-alarm rate.
8. **Findings.** Waiting took {{results:main/diabetes|0|30|event_first|step15/maturity_cusum/rmdt|f1}} days and adjusting {{results:main/diabetes|0|30|event_first|step15/adjusted_cusum/rmdt|f1}}. More patients did not shorten the wait for labels. Slower labels made the waiting chart raise a false alarm every time. A chart that learned the delay still failed ({{posthoc_learned_delay:slower/learned_cusum/p365|p1}}%), because it learned too late. A 75-day window held up but took {{posthoc_long_window:step15/maturity75_cusum/rmdt|f1}} days.
9. **Main limitations.** Delays were assumed. No hospital's real label dates were used.
10. **What could invalidate it.** Real delays shaped differently, gradual changes, or a better learning method.
11. **Independently reproduced.** Charts and main results by separate code from the same AI; one setting by a complete second simulation. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** First Journal of Biomedical Informatics; then JAMIA or Artificial Intelligence in Medicine; BMC Medical Informatics and Decision Making if a fee is acceptable. See PUBLICATION_STRATEGY.md.
14. **Fees.** The first three appear to offer a subscription route without a charge; for two of them this is not confirmed. BMC Medical Informatics and Decision Making is fully open access and charges.
15. **Expect these objections.** "Updating beating waiting is old news." We agree and say so. "The timing is invented." True; the mechanisms are the contribution. "Just use a longer window, or learn the delay." We tested both. Answers are in `12_Peer_Review/internal_review.md`.
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "How long can a clinical risk model deteriorate unnoticed when outcomes arrive late? A simulation study of delayed and incomplete labels" as an original research article.

Hospitals are advised to monitor deployed risk models, but the outcomes needed arrive late, at different times for events and non-events, and sometimes never. We built simulated streams from real patients and predictions and compared monitoring strategies set to the same false-alarm rate. Adjusting for delay detected deterioration {{results:primary/estimate|f1}} days sooner than waiting for labels to mature, which agrees with earlier surgical monitoring research. The newer finding is that this matching broke down when hospital operations changed. When labels slowed, a fixed 43-day window raised false alarms in every stream, and a chart that learned the delay from recent dates did so in {{posthoc_learned_delay:slower/learned_cusum/p365|p1}}%.

All timing was simulated, as the title and abstract state, and three analyses were post hoc and are labelled. The data are public and de-identified. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests, ethics determination.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Simulation study working checklist (ADEMP)
Based on the structure in Morris 2019 (10.1002/sim.8086), of which the abstract was read; item wording is ours. If the journal asks for TRIPOD+AI, complete the official form for the two risk models.

| Topic | Where | State |
|---|---|---|
| Aims | Introduction, last paragraph | Done |
| Data-generating mechanisms | Methods, Simulated streams | Done; assumptions stated as assumptions |
| Estimands | Methods, Outcomes and analysis | Done |
| Methods compared | Methods, Monitoring strategies | Done |
| Performance measures | Methods, Outcomes and analysis | Done |
| Number of replicates and Monte Carlo error | Methods; intervals throughout | Done |
| Seeds and software | Code, REPRODUCIBILITY_GUIDE.md | Done |
| Protocol and registration | Methods | Done; not registered |
| Post hoc analyses labelled | Results; Tables 3, 4, S3, S4 | Done |
| Risk models: data, outcome, predictors, performance | Methods; Table 1 | Brief |
| Limitations | Discussion | Done |
| Ethics, funding, interests | Statements | Author |
| Code sharing | Statement | Code link: author |
=== 10_Supplement/supplement.md
# Supplement

Scenario codes: casemix, sicker patients; vol_up/vol_down, volume ×1.5/×0.67; faster/slower, mean lag 1/15 days; asc_up/asc_down, event capture 100%/75%; step15 etc., odds ratio 1.5; feed, half of predictions swapped. Brackets: 95% simulation intervals.

**Table S1. False-alarm probability within 365 days (%), ICU mortality model, 10 patients per day, events recorded first.**

| Scenario | Chart | Oracle | Complete-case | Maturity window | Delay-adjusted |
|--------------------|----------|----------|----------|----------|----------|
| none | cusum | 11.7 (10.2 to 13.3) | 9.9 (8.5 to 11.5) | 10.3 (8.8 to 12.1) | 10.2 (8.7 to 12.0) |
| none | oe | 10.1 (8.6 to 11.8) | 9.7 (8.4 to 11.4) | 9.5 (8.0 to 10.9) | 9.6 (7.9 to 11.4) |
| casemix | cusum | 26.9 (24.4 to 28.9) | 29.6 (26.8 to 32.6) | 22.1 (20.0 to 24.6) | 23.5 (20.9 to 26.1) |
| casemix | oe | 0.1 (0.0 to 0.2) | 0.4 (0.1 to 0.7) | 1.5 (0.9 to 2.1) | 0.7 (0.3 to 1.0) |
| vol_up | cusum | 16.2 (14.0 to 18.0) | 20.1 (17.8 to 22.4) | 14.4 (12.2 to 16.3) | 12.8 (10.6 to 15.0) |
| vol_up | oe | 2.6 (2.0 to 3.5) | 4.5 (3.6 to 5.4) | 3.5 (2.6 to 4.5) | 1.9 (1.3 to 2.8) |
| vol_down | cusum | 8.6 (7.0 to 9.9) | 7.2 (5.9 to 8.5) | 8.1 (6.3 to 9.4) | 7.6 (6.3 to 9.4) |
| vol_down | oe | 29.2 (27.1 to 31.8) | 33.6 (30.6 to 36.4) | 27.8 (25.2 to 30.0) | 31.1 (28.0 to 34.7) |
| faster | cusum | 11.6 (9.8 to 13.2) | 11.6 (9.8 to 13.4) | 6.9 (5.5 to 8.2) | 11.7 (9.8 to 13.9) |
| faster | oe | 10.3 (8.6 to 12.1) | 4.1 (3.1 to 5.1) | 5.8 (4.6 to 7.4) | 52.1 (48.8 to 56.0) |
| slower | cusum | 10.2 (8.3 to 11.5) | 9.8 (8.2 to 11.6) | 99.5 (99.1 to 99.8) | 13.6 (11.6 to 15.6) |
| slower | oe | 9.2 (7.8 to 10.6) | 75.8 (72.8 to 78.5) | 99.7 (99.5 to 99.9) | 0.4 (0.1 to 0.7) |
| asc_up | cusum | 10.4 (8.8 to 12.0) | 39.3 (36.4 to 42.3) | 43.9 (40.8 to 46.9) | 38.4 (35.1 to 41.8) |
| asc_up | oe | 10.0 (8.6 to 11.6) | 24.9 (22.2 to 27.5) | 32.0 (29.0 to 34.9) | 52.2 (48.4 to 56.4) |
| asc_down | cusum | 9.4 (7.8 to 10.7) | 2.9 (2.2 to 3.7) | 1.9 (1.2 to 2.5) | 1.1 (0.7 to 1.7) |
| asc_down | oe | 9.9 (8.4 to 11.8) | 1.7 (1.1 to 2.4) | 1.8 (1.1 to 2.5) | 0.6 (0.3 to 1.0) |

**Table S2. Deterioration alarmed within 90 days (%) and median days to alarm, readmission model, 30 patients per day, events recorded first.**

| Scenario | Chart | Oracle | Complete-case | Maturity window | Delay-adjusted |
|--------------------|----------|----------|----------|----------|----------|
| step15 | cusum | 99.9 (99.8 to 100.0); median 22 | 97.2 (96.4 to 97.9); median 50 | 92.4 (91.1 to 93.6); median 66 | 98.8 (98.0 to 99.2); median 48 |
| step15 | oe | 100.0 (99.9 to 100.0); median 31 | 98.0 (97.3 to 98.7); median 51 | 86.3 (84.8 to 88.1); median 76 | 98.2 (97.6 to 98.8); median 49 |
| step125 | cusum | 72.2 (69.9 to 74.8); median 57 | 43.8 (41.2 to 46.7); median 101 | 37.1 (34.6 to 40.1); median 106 | 52.9 (50.0 to 55.7); median 86 |
| step125 | oe | 78.2 (76.0 to 80.2); median 56 | 52.5 (49.7 to 56.2); median 86 | 31.2 (28.7 to 33.7); median 102 | 55.9 (53.3 to 58.4); median 82 |
| step20 | cusum | 100.0 (100.0 to 100.0); median 10 | 100.0 (100.0 to 100.0); median 34 | 100.0 (100.0 to 100.0); median 53 | 100.0 (100.0 to 100.0); median 34 |
| step20 | oe | 100.0 (100.0 to 100.0); median 17 | 100.0 (100.0 to 100.0); median 38 | 100.0 (100.0 to 100.0); median 61 | 100.0 (100.0 to 100.0); median 36 |
| gradual | cusum | 48.3 (45.9 to 50.9); median 92 | 16.5 (14.7 to 18.4); median 119 | 6.8 (5.5 to 8.0); median 137 | 18.6 (16.3 to 21.2); median 114 |
| gradual | oe | 50.8 (48.1 to 53.3); median 90 | 16.8 (14.8 to 18.9); median 117 | 4.9 (3.9 to 6.0); median 136 | 20.2 (18.4 to 22.3); median 114 |
| prevalence | cusum | 99.9 (99.7 to 100.0); median 20 | 98.2 (97.6 to 98.8); median 47 | 94.4 (93.3 to 95.4); median 64 | 98.8 (98.2 to 99.2); median 46 |
| prevalence | oe | 99.9 (99.8 to 100.0); median 29 | 98.6 (98.0 to 99.1); median 49 | 90.9 (89.5 to 92.2); median 74 | 98.9 (98.4 to 99.4); median 48 |
| feed | cusum | 2.4 (1.7 to 3.2); median 365 | 3.1 (2.3 to 3.9); median 365 | 2.2 (1.7 to 2.9); median 365 | 2.7 (2.0 to 3.5); median 365 |
| feed | oe | 2.9 (2.1 to 3.8); median 365 | 3.3 (2.5 to 4.2); median 365 | 2.1 (1.5 to 2.9); median 365 | 2.7 (2.0 to 3.5); median 365 |
| step15+vol_down | cusum | 98.4 (97.9 to 99.0); median 32 | 78.0 (75.9 to 80.2); median 71 | 74.0 (71.9 to 76.0); median 76 | 90.0 (88.4 to 91.5); median 59 |
| step15+vol_down | oe | 99.7 (99.4 to 99.9); median 37 | 95.5 (94.2 to 96.4); median 56 | 76.8 (74.3 to 78.9); median 81 | 96.4 (95.5 to 97.2); median 52 |
| step15+slower | cusum | 100.0 (99.9 to 100.0); median 21 | 99.4 (99.1 to 99.8); median 48 | 100.0 (100.0 to 100.0); median 56 | 100.0 (100.0 to 100.0); median 50 |
| step15+slower | oe | 100.0 (99.9 to 100.0); median 31 | 100.0 (100.0 to 100.0); median 49 | 100.0 (100.0 to 100.0); median 64 | 7.1 (6.0 to 8.4); median 365 |
| step15+asc_down | cusum | 99.9 (99.8 to 100.0); median 22 | 39.0 (36.6 to 41.2); median 111 | 32.6 (29.7 to 35.3); median 114 | 52.9 (50.1 to 55.5); median 87 |
| step15+asc_down | oe | 100.0 (99.8 to 100.0); median 31 | 50.1 (46.7 to 53.0); median 90 | 28.8 (26.3 to 31.1); median 104 | 39.1 (36.6 to 41.9); median 114 |

A median of 365 means that at least half of streams never alarmed.

**Table S3 (post hoc). False-alarm probability (%) by new mean label lag, no deterioration.** Baseline mean lag is 5 days.

| Mean lag | Chart | Oracle | Complete-case | Maturity window (43 d) | Delay-adjusted | Non-events / events arrived by day 43 |
|----------------------------|----------|----------|----------|----------|----------|----------|
| 7 | cusum | 9.6 | 9.6 | 33.6 | 9.7 | 88% / 98% |
| 7 | oe | 11.5 | 24.1 | 45.5 | 2.6 | 88% / 98% |
| 10 | cusum | 8.7 | 12.4 | 92.5 | 13.5 | 74% / 93% |
| 10 | oe | 9.8 | 60.1 | 98.8 | 0.6 | 74% / 93% |
| 15 | cusum | 9.8 | 17.5 | 100.0 | 38.6 | 56% / 83% |
| 15 | oe | 10.8 | 97.8 | 100.0 | 0.5 | 56% / 83% |

**Table S4 (post hoc). Learned-delay CUSUM: false alarms over time after labels slow (cumulative %).**

| Chart | Setting | Day 30 | Day 45 | Day 60 | Day 75 | Day 90 | Day 120 | Day 180 | Day 365 |
|----------------------------|----------|----------|----------|----------|----------|----------|----------|----------|----------|
| known_cusum | none | 1.0 | 1.7 | 2.2 | 2.4 | 3.1 | 3.9 | 5.3 | 9.8 |
| known_cusum | slower | 0.5 | 0.5 | 13.6 | 27.5 | 30.6 | 32.4 | 34.2 | 39.0 |
| learned_cusum | none | 1.2 | 1.8 | 2.4 | 2.8 | 3.3 | 4.0 | 5.0 | 9.1 |
| learned_cusum | slower | 0.5 | 0.5 | 20.1 | 30.3 | 33.4 | 34.2 | 36.2 | 41.3 |

Estimated share of recorded non-events arriving by day 43 after the slowdown (true value before, 96%; after, 56%): day 45, 96%; day 60, 90%; day 75, 81%; day 90, 71%; day 105, 60%; day 120, 57%.
