=== README.md
# P02. Does discarding poor-quality wrist PPG make the rest unrepresentative?
Splits the error of a person's session mean heart rate into selection error (which windows are kept) and measurement error (misreading them).

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `WORK=/folder/with/5GB sh run_all.sh`
- **Every participant's result:** `05_Results/participants.csv`
- **Trace a number:** `NUMERICAL_AUDIT.csv`
=== PROJECT_STATUS.md
# Status: AWAITING AUTHOR REVIEW
Updated 2026-12-28. Not submission-ready.

| Stage | State |
|---|---|
| Literature | Structured search; eight closest papers compared, mostly from abstracts |
| Protocol | v1.0 written after feasibility work on three participants and before the full run; not in git at that moment; additions listed |
| Analysis | Complete |
| Verification | Main results reproduced by separately written code from the same AI system; no human verification |
| Manuscript | Drafted |
| Open | Author's own check, author statements, public code link, target journal's rules; ideally a third, larger dataset |
=== NOVELTY_ASSESSMENT.md
# Novelty assessment
**Decision: PROCEED.**

**Already known.** Wrist PPG is less accurate during movement. Quality indices raise accuracy and lower coverage. Gaps distort heart-rate variability. Data can be missing not at random.

**Not found.** Any measurement of how far quality filtering shifts a person's session heart rate, separated from measurement error, against a complete ECG and against random deletion.

**Closest work.** Singh and Kaur (IEEE Sensors Letters, 10.1109/lsens.2026.3760465) use the same daily-activity data and compare coverage and accuracy. **Read it in full before submission;** only the abstract was read here.

**Defensible contribution.** (1) A simple split of the error into selection and measurement. (2) Its size in 15 people. (3) Evidence that acceleration, which is always recorded, can largely correct the selection.

**Do not claim.** That filtering harms session averages in general (the primary result was inconclusive), that these sizes apply to commercial devices or patients, or that the exercise data replicated the finding.

**Search limits.** Crossref, PubMed, Europe PMC, OpenAlex, arXiv and web search on 2026-12-28. Engineering conference papers and theses were not searched systematically.
=== DATA_PROVENANCE.md
# Data provenance
| | PPG-DaLiA | Wrist PPG During Exercise |
|---|---|---|
| Source | https://archive.ics.uci.edu/dataset/495/ppg+dalia | https://physionet.org/content/wrist/1.0.0/ (AWS mirror) |
| DOI | 10.24432/C53890 | 10.13026/C2PQ1X |
| Licence | CC BY 4.0 | Open Data Commons Attribution 1.0 |
| People | {{results:dalia/people|i}} | {{results:wrist/people|i}} |
| Main windows | {{results:dalia/windows|i}} ({{results:dalia/hours|f1}} h) | {{results:wrist/windows|i}} ({{results:wrist/hours|f1}} h) |
| Used | Wrist BVP 64 Hz, wrist acceleration 32 Hz, activity, ECG heart rate, R peaks | PPG and wide-range acceleration 256 Hz (reduced to 64 Hz), R peaks |

**Integrity.** `04_Code/data.sha256` lists hashes of every file. The PhysioNet signal, header and annotation files matched its published checksums.

**Handling.** PPG-DaLiA is distributed as Python pickles, which can run code when opened; `01_extract.py` reads them with a restricted loader. Raw data are not in this folder.

**Synchronisation.** PPG-DaLiA was aligned by its authors using a double tap. In every recording, clean PPG windows matched the ECG best at a shift of 2 seconds or less. In the exercise data, both devices share a start time according to the authors; the spectrograms showed alignment wherever a pulse was visible, but a numerical check was not possible in most records.

**Reference.** The supplied ECG labels agreed within 0.5 bpm with rates recalculated from the supplied R peaks in {{results:dalia/label_check/within_half_bpm|p1}}% of windows; {{results:dalia/label_check/windows_over_half_bpm|i}} differed. The differences were not investigated one by one.

**Polarity.** Both PPG traces were inverted so that pulses point upward, based on three development participants.
=== STATISTICAL_ANALYSIS_PLAN.md
# Statistical analysis plan
Fixed in `PROTOCOL.md` before the full run. Internal; not publicly preregistered.

- **Unit:** the participant.
- **Primary outcome:** absolute error of the session mean heart rate after keeping the best 50% of windows, minus its mean over 2,000 random deletions of the same number; daily-activity data; template-correlation index; motion-subtracted spectral peak.
- **Key secondary:** selection error (ECG mean, retained minus all).
- **Interval and test:** 95% t interval; exact sign-flip permutation test. Bootstrap percentile intervals are in `results.json`.
- **Meaningful difference:** 3 bpm (judgement).
- **Datasets:** analysed separately, never pooled.
- **Multiplicity:** one primary contrast; the rest is descriptive and uncorrected.
=== REPRODUCIBILITY_GUIDE.md
# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock -r requirements.txt
WORK=/folder/with/5GB sh run_all.sh
```
Needs pandoc and an internet connection. The download is 2.9 GB. Analysis takes about 5 to 10 minutes on a busy four-core machine; the rest a few minutes.

| Script | Produces |
|---|---|
| 00_fetch.sh, 01_extract.py | Data, reduced to what is used |
| 02_windows.py (uses common.py) | One table of windows per dataset |
| 03_analyse.py | results.json, participants.csv, curves.csv, activity.csv |
| 04_posthoc.py | posthoc.json |
| 05_figures.py | Figures 1 to 3 |

Checks: `06_Validation/known_answers.py`, `independent_check.py`. Seeds are fixed. `run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system.
=== VALIDATION_REPORT.md
# Validation report
**Who checked.** The same AI system wrote the study code and the check. Neither a second AI agent nor a second person was involved.

**Known-answer, null and broken cases:** {{known:passed|i}} of {{known:total|i}} pass (`05_Results/known.json`). They include synthetic pulses with a known rate, motion stronger than the pulse, a four-window example worked by hand, random indices (selection error and primary contrast near zero), an index that rejects high heart rates (selection strongly negative), and a misaligned reference (error rises).

**Main results recomputed from the extracted signals**, with separately written filtering, spectra, beat detection, template index, reference rates and tests

| | Study | Check |
|---|---|---|
| Daily activity: windows | {{results:dalia/windows|i}} | {{independent:dalia/windows|i}} |
| Daily activity: primary outcome | {{results:dalia/primary/primary/mean|s2}} | {{independent:dalia/primary|s2}} |
| Daily activity: P | {{results:dalia/primary/primary/p|f3}} | {{independent:dalia/primary_p|f3}} |
| Daily activity: selection error | {{results:dalia/primary/S/mean|s2}} | {{independent:dalia/S|s2}} |
| Daily activity: measurement error | {{results:dalia/primary/M/mean|s2}} | {{independent:dalia/M|s2}} |
| Exercise: primary outcome | {{results:wrist/primary/primary/mean|s2}} | {{independent:wrist/primary|s2}} |
| Exercise: selection error | {{results:wrist/primary/S/mean|s2}} | {{independent:wrist/S|s2}} |
| Exercise: measurement error | {{results:wrist/primary/M/mean|s2}} | {{independent:wrist/M|s2}} |

Small differences are expected: the check filters in the frequency domain and computes the reference from R peaks.

**External plausibility.** Mean error per window in the daily-activity data was {{results:dalia/primary/mae_all/mean|f1}} bpm; the dataset's authors report 15.56 bpm for a comparable method (SpaMa) with overlapping windows.

**Shared pieces.** Extracted signals, polarity, the algorithm's definition and its constants.

**Not checked independently:** other estimators and indices, remedies, activity retention, peak and time above 100 bpm, sensitivity and post hoc analyses, confidence intervals, figures.
=== AUTHOR_REVIEW_CHECKLIST.md
# What you need to check yourself
- [ ] Read the manuscript in full and be able to explain selection error, measurement error and why they add up.
- [ ] Take two people from `05_Results/participants.csv` and confirm S + M = T by hand.
- [ ] Read Singh and Kaur 2026 (10.1109/lsens.2026.3760465) in full; it uses the same data.
- [ ] Read Reiss 2019, Orphanidou 2015, Nelson 2020 and Mühlen 2021 in full.
- [ ] Decide whether 3 bpm is a sensible meaningful difference, and whether the title is fair given an inconclusive primary outcome.
- [ ] Look at the raw PPG of one walking and one sitting period and judge whether the index makes sense.
- [ ] Decide whether the exercise data belong in the main text or the supplement.
- [ ] Rerun at least `03_analyse.py`.
- [ ] Trace ten numbers through `NUMERICAL_AUDIT.csv`.
- [ ] Consider adding a larger dataset with 24-hour ECG; this would answer the strongest objection.
- [ ] Check every reference against its DOI.
- [ ] Complete ethics determination, funding, interests, contributions, ORCID and code link.
=== AUTHOR_BRIEF.md
# Plain-language brief

1. **Question.** When poor-quality wrist heart-rate signals are thrown away, do the remaining data still describe the person's session?
2. **Why it matters.** Wearable studies report accuracy after discarding bad data. Averages and time above a threshold come from what is left.
3. **What was known.** Movement ruins the signal; filtering improves accuracy and reduces coverage.
4. **What is new.** The size of the shift in each person's average, separated from reading errors, using an ECG that kept recording throughout.
5. **Data.** Two open datasets: 15 people in daily activities, 8 exercising. Real people, de-identified.
6. **Analyses.** Kept the best half of 8-second windows and compared the session average with the full ECG and with random deletion.
7. **Why these.** Random deletion loses as much data without choosing which.
8. **Findings.** Error per reading halved ({{results:dalia/primary/mae_all/mean|f1}} to {{results:dalia/primary/mae/mean|f1}} bpm). The session average was not clearly better than with random deletion ({{results:dalia/primary/primary/mean|s1}} bpm, 95% CI {{results:dalia/primary/primary/ci|s1}}): this is the primary result and it is inconclusive. The kept windows came from calmer periods, with a true average {{results:dalia/primary/S/mean|s1}} bpm from the session's, in the same direction in all 15 people. Weighting by movement removed most of that.
9. **Main limitations.** Very few people; simple algorithms; one dataset carries the finding; the exercise data were too noisy to say anything.
10. **What could invalidate it.** A flaw in the ECG reference during movement, or behaviour in patients that differs from these mostly young volunteers.
11. **Independently reproduced.** Main results by separate code from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggestions, not checked against current journal rules: Physiological Measurement; JMIR mHealth and uHealth; Sensors. See PUBLICATION_STRATEGY.md if present.
14. **Fees.** Check on the day. Open-access journals charge; Physiological Measurement has offered a subscription route.
15. **Expect these objections.** "Fifteen people." "Obvious." "Your algorithm is poor." Answers are in `12_Peer_Review/internal_review.md`.
=== 12_Peer_Review/internal_review.md
# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | n = 15 and 8 | Major | **Not resolved.** Participant is the unit; all shown; exact tests; wide intervals stated. Selection error was negative in 15 of 15 |
| 2 | Statistician | The primary outcome is null, yet the title is positive | Major | Abstract and results give the primary result first and say it is inconclusive. The title rests on error per window and selection error, both consistent in all 15. The author should judge |
| 3 | Engineer | The heart-rate method is poor, so the total error is an artefact | Major | Selection error does not involve the method. Four methods reported; better ones gained less from filtering |
| 4 | Engineer | A cherry-picked quality index | Moderate | Fixed beforehand; four indices and an oracle all show negative selection error |
| 5 | Sceptic | Obvious: movement raises heart rate and spoils PPG | Moderate | The direction is obvious; its size, its cancellation of the accuracy gain, and the correction were not known |
| 6 | Methods | Gaps cluster, so random deletion is too easy a comparison | Moderate | Shifted-gap comparison: {{results:dalia/primary/absS_shift|f1}} versus {{results:dalia/primary/absS|f1}} bpm |
| 7 | Methods | Three participants were used for development | Moderate | Omitting S1 and S2: selection error {{results:dalia/sensitivity/without_development/S/mean|s1}} bpm |
| 8 | Physiologist | The protocol packs activity into 2.5 h; a real day differs | Major | **Not resolved.** Stated as a limitation |
| 9 | Editor | The second dataset does not replicate | Major | Reported as uninformative and not removed; the PPG tracked arm movement in most records |
| 10 | Methods | Weighting was tested where it was likely to work | Moderate | It failed when the filter was acceleration itself; this is reported |

**Recommendation:** suitable as a short methods paper. A larger dataset with long ECG would change it from suggestive to convincing.
=== 10_Supplement/supplement.md
# Supplement

## S1. Every participant, best 50% of windows retained (bpm)
Daily activity (D) and exercise (W). Full table: `05_Results/participants.csv`.

| Person | ECG mean | Error per window, all | Error per window, retained | Selection error | Measurement error | Total error | Absolute total error, random deletion | Selection error, acceleration weighted |
|---|---|---|---|---|---|---|---|---|
| D1 | {{participants:person=D1/ecg_mean|f1}} | {{participants:person=D1/mae_all|f1}} | {{participants:person=D1/mae|f1}} | {{participants:person=D1/S|s1}} | {{participants:person=D1/M|s1}} | {{participants:person=D1/T|s1}} | {{participants:person=D1/rT|f1}} | {{participants:person=D1/S_accel|s1}} |
| D2 | {{participants:person=D2/ecg_mean|f1}} | {{participants:person=D2/mae_all|f1}} | {{participants:person=D2/mae|f1}} | {{participants:person=D2/S|s1}} | {{participants:person=D2/M|s1}} | {{participants:person=D2/T|s1}} | {{participants:person=D2/rT|f1}} | {{participants:person=D2/S_accel|s1}} |
| D3 | {{participants:person=D3/ecg_mean|f1}} | {{participants:person=D3/mae_all|f1}} | {{participants:person=D3/mae|f1}} | {{participants:person=D3/S|s1}} | {{participants:person=D3/M|s1}} | {{participants:person=D3/T|s1}} | {{participants:person=D3/rT|f1}} | {{participants:person=D3/S_accel|s1}} |
| D4 | {{participants:person=D4/ecg_mean|f1}} | {{participants:person=D4/mae_all|f1}} | {{participants:person=D4/mae|f1}} | {{participants:person=D4/S|s1}} | {{participants:person=D4/M|s1}} | {{participants:person=D4/T|s1}} | {{participants:person=D4/rT|f1}} | {{participants:person=D4/S_accel|s1}} |
| D5 | {{participants:person=D5/ecg_mean|f1}} | {{participants:person=D5/mae_all|f1}} | {{participants:person=D5/mae|f1}} | {{participants:person=D5/S|s1}} | {{participants:person=D5/M|s1}} | {{participants:person=D5/T|s1}} | {{participants:person=D5/rT|f1}} | {{participants:person=D5/S_accel|s1}} |
| D6 | {{participants:person=D6/ecg_mean|f1}} | {{participants:person=D6/mae_all|f1}} | {{participants:person=D6/mae|f1}} | {{participants:person=D6/S|s1}} | {{participants:person=D6/M|s1}} | {{participants:person=D6/T|s1}} | {{participants:person=D6/rT|f1}} | {{participants:person=D6/S_accel|s1}} |
| D7 | {{participants:person=D7/ecg_mean|f1}} | {{participants:person=D7/mae_all|f1}} | {{participants:person=D7/mae|f1}} | {{participants:person=D7/S|s1}} | {{participants:person=D7/M|s1}} | {{participants:person=D7/T|s1}} | {{participants:person=D7/rT|f1}} | {{participants:person=D7/S_accel|s1}} |
| D8 | {{participants:person=D8/ecg_mean|f1}} | {{participants:person=D8/mae_all|f1}} | {{participants:person=D8/mae|f1}} | {{participants:person=D8/S|s1}} | {{participants:person=D8/M|s1}} | {{participants:person=D8/T|s1}} | {{participants:person=D8/rT|f1}} | {{participants:person=D8/S_accel|s1}} |
| D9 | {{participants:person=D9/ecg_mean|f1}} | {{participants:person=D9/mae_all|f1}} | {{participants:person=D9/mae|f1}} | {{participants:person=D9/S|s1}} | {{participants:person=D9/M|s1}} | {{participants:person=D9/T|s1}} | {{participants:person=D9/rT|f1}} | {{participants:person=D9/S_accel|s1}} |
| D10 | {{participants:person=D10/ecg_mean|f1}} | {{participants:person=D10/mae_all|f1}} | {{participants:person=D10/mae|f1}} | {{participants:person=D10/S|s1}} | {{participants:person=D10/M|s1}} | {{participants:person=D10/T|s1}} | {{participants:person=D10/rT|f1}} | {{participants:person=D10/S_accel|s1}} |
| D11 | {{participants:person=D11/ecg_mean|f1}} | {{participants:person=D11/mae_all|f1}} | {{participants:person=D11/mae|f1}} | {{participants:person=D11/S|s1}} | {{participants:person=D11/M|s1}} | {{participants:person=D11/T|s1}} | {{participants:person=D11/rT|f1}} | {{participants:person=D11/S_accel|s1}} |
| D12 | {{participants:person=D12/ecg_mean|f1}} | {{participants:person=D12/mae_all|f1}} | {{participants:person=D12/mae|f1}} | {{participants:person=D12/S|s1}} | {{participants:person=D12/M|s1}} | {{participants:person=D12/T|s1}} | {{participants:person=D12/rT|f1}} | {{participants:person=D12/S_accel|s1}} |
| D13 | {{participants:person=D13/ecg_mean|f1}} | {{participants:person=D13/mae_all|f1}} | {{participants:person=D13/mae|f1}} | {{participants:person=D13/S|s1}} | {{participants:person=D13/M|s1}} | {{participants:person=D13/T|s1}} | {{participants:person=D13/rT|f1}} | {{participants:person=D13/S_accel|s1}} |
| D14 | {{participants:person=D14/ecg_mean|f1}} | {{participants:person=D14/mae_all|f1}} | {{participants:person=D14/mae|f1}} | {{participants:person=D14/S|s1}} | {{participants:person=D14/M|s1}} | {{participants:person=D14/T|s1}} | {{participants:person=D14/rT|f1}} | {{participants:person=D14/S_accel|s1}} |
| D15 | {{participants:person=D15/ecg_mean|f1}} | {{participants:person=D15/mae_all|f1}} | {{participants:person=D15/mae|f1}} | {{participants:person=D15/S|s1}} | {{participants:person=D15/M|s1}} | {{participants:person=D15/T|s1}} | {{participants:person=D15/rT|f1}} | {{participants:person=D15/S_accel|s1}} |
| W1 | {{participants:person=W1/ecg_mean|f1}} | {{participants:person=W1/mae_all|f1}} | {{participants:person=W1/mae|f1}} | {{participants:person=W1/S|s1}} | {{participants:person=W1/M|s1}} | {{participants:person=W1/T|s1}} | {{participants:person=W1/rT|f1}} | {{participants:person=W1/S_accel|s1}} |
| W2 | {{participants:person=W2/ecg_mean|f1}} | {{participants:person=W2/mae_all|f1}} | {{participants:person=W2/mae|f1}} | {{participants:person=W2/S|s1}} | {{participants:person=W2/M|s1}} | {{participants:person=W2/T|s1}} | {{participants:person=W2/rT|f1}} | {{participants:person=W2/S_accel|s1}} |
| W3 | {{participants:person=W3/ecg_mean|f1}} | {{participants:person=W3/mae_all|f1}} | {{participants:person=W3/mae|f1}} | {{participants:person=W3/S|s1}} | {{participants:person=W3/M|s1}} | {{participants:person=W3/T|s1}} | {{participants:person=W3/rT|f1}} | {{participants:person=W3/S_accel|s1}} |
| W4 | {{participants:person=W4/ecg_mean|f1}} | {{participants:person=W4/mae_all|f1}} | {{participants:person=W4/mae|f1}} | {{participants:person=W4/S|s1}} | {{participants:person=W4/M|s1}} | {{participants:person=W4/T|s1}} | {{participants:person=W4/rT|f1}} | {{participants:person=W4/S_accel|s1}} |
| W5 | {{participants:person=W5/ecg_mean|f1}} | {{participants:person=W5/mae_all|f1}} | {{participants:person=W5/mae|f1}} | {{participants:person=W5/S|s1}} | {{participants:person=W5/M|s1}} | {{participants:person=W5/T|s1}} | {{participants:person=W5/rT|f1}} | {{participants:person=W5/S_accel|s1}} |
| W6 | {{participants:person=W6/ecg_mean|f1}} | {{participants:person=W6/mae_all|f1}} | {{participants:person=W6/mae|f1}} | {{participants:person=W6/S|s1}} | {{participants:person=W6/M|s1}} | {{participants:person=W6/T|s1}} | {{participants:person=W6/rT|f1}} | {{participants:person=W6/S_accel|s1}} |
| W8 | {{participants:person=W8/ecg_mean|f1}} | {{participants:person=W8/mae_all|f1}} | {{participants:person=W8/mae|f1}} | {{participants:person=W8/S|s1}} | {{participants:person=W8/M|s1}} | {{participants:person=W8/T|s1}} | {{participants:person=W8/rT|f1}} | {{participants:person=W8/S_accel|s1}} |
| W9 | {{participants:person=W9/ecg_mean|f1}} | {{participants:person=W9/mae_all|f1}} | {{participants:person=W9/mae|f1}} | {{participants:person=W9/S|s1}} | {{participants:person=W9/M|s1}} | {{participants:person=W9/T|s1}} | {{participants:person=W9/rT|f1}} | {{participants:person=W9/S_accel|s1}} |

## S2. Quality indices, 50% retained, motion-subtracted spectral peak
| Data | Index | Error per window | Selection error (95% CI) | Absolute total error | Primary contrast (95% CI) | Absolute selection error after acceleration weighting |
|---|---|---|---|---|---|---|
| Daily activity | Template correlation (primary) | {{results:dalia/index/template/mae/mean|f1}} | {{results:dalia/index/template/S/mean|s1}} ({{results:dalia/index/template/S/ci|s1}}) | {{results:dalia/index/template/absT|f1}} | {{results:dalia/index/template/primary/mean|s1}} ({{results:dalia/index/template/primary/ci|s1}}) | {{results:dalia/index/template/remedy_accel/absS|f1}} |
| Daily activity | Skewness | {{results:dalia/index/skew/mae/mean|f1}} | {{results:dalia/index/skew/S/mean|s1}} ({{results:dalia/index/skew/S/ci|s1}}) | {{results:dalia/index/skew/absT|f1}} | {{results:dalia/index/skew/primary/mean|s1}} ({{results:dalia/index/skew/primary/ci|s1}}) | {{results:dalia/index/skew/remedy_accel/absS|f1}} |
| Daily activity | Spectral purity | {{results:dalia/index/purity/mae/mean|f1}} | {{results:dalia/index/purity/S/mean|s1}} ({{results:dalia/index/purity/S/ci|s1}}) | {{results:dalia/index/purity/absT|f1}} | {{results:dalia/index/purity/primary/mean|s1}} ({{results:dalia/index/purity/primary/ci|s1}}) | {{results:dalia/index/purity/remedy_accel/absS|f1}} |
| Daily activity | Low acceleration | {{results:dalia/index/accel/mae/mean|f1}} | {{results:dalia/index/accel/S/mean|s1}} ({{results:dalia/index/accel/S/ci|s1}}) | {{results:dalia/index/accel/absT|f1}} | {{results:dalia/index/accel/primary/mean|s1}} ({{results:dalia/index/accel/primary/ci|s1}}) | {{results:dalia/index/accel/remedy_accel/absS|f1}} |
| Daily activity | Oracle | {{results:dalia/index/oracle/mae/mean|f1}} | {{results:dalia/index/oracle/S/mean|s1}} ({{results:dalia/index/oracle/S/ci|s1}}) | {{results:dalia/index/oracle/absT|f1}} | {{results:dalia/index/oracle/primary/mean|s1}} ({{results:dalia/index/oracle/primary/ci|s1}}) | {{results:dalia/index/oracle/remedy_accel/absS|f1}} |
| Exercise | Template correlation (primary) | {{results:wrist/index/template/mae/mean|f1}} | {{results:wrist/index/template/S/mean|s1}} ({{results:wrist/index/template/S/ci|s1}}) | {{results:wrist/index/template/absT|f1}} | {{results:wrist/index/template/primary/mean|s1}} ({{results:wrist/index/template/primary/ci|s1}}) | {{results:wrist/index/template/remedy_accel/absS|f1}} |
| Exercise | Skewness | {{results:wrist/index/skew/mae/mean|f1}} | {{results:wrist/index/skew/S/mean|s1}} ({{results:wrist/index/skew/S/ci|s1}}) | {{results:wrist/index/skew/absT|f1}} | {{results:wrist/index/skew/primary/mean|s1}} ({{results:wrist/index/skew/primary/ci|s1}}) | {{results:wrist/index/skew/remedy_accel/absS|f1}} |
| Exercise | Spectral purity | {{results:wrist/index/purity/mae/mean|f1}} | {{results:wrist/index/purity/S/mean|s1}} ({{results:wrist/index/purity/S/ci|s1}}) | {{results:wrist/index/purity/absT|f1}} | {{results:wrist/index/purity/primary/mean|s1}} ({{results:wrist/index/purity/primary/ci|s1}}) | {{results:wrist/index/purity/remedy_accel/absS|f1}} |
| Exercise | Low acceleration | {{results:wrist/index/accel/mae/mean|f1}} | {{results:wrist/index/accel/S/mean|s1}} ({{results:wrist/index/accel/S/ci|s1}}) | {{results:wrist/index/accel/absT|f1}} | {{results:wrist/index/accel/primary/mean|s1}} ({{results:wrist/index/accel/primary/ci|s1}}) | {{results:wrist/index/accel/remedy_accel/absS|f1}} |
| Exercise | Oracle | {{results:wrist/index/oracle/mae/mean|f1}} | {{results:wrist/index/oracle/S/mean|s1}} ({{results:wrist/index/oracle/S/ci|s1}}) | {{results:wrist/index/oracle/absT|f1}} | {{results:wrist/index/oracle/primary/mean|s1}} ({{results:wrist/index/oracle/primary/ci|s1}}) | {{results:wrist/index/oracle/remedy_accel/absS|f1}} |

## S3. Heart-rate methods, 50% retained, template correlation
| Data | Method | Error per window | Selection error (95% CI) | Absolute total error | Primary contrast (95% CI) | Absolute selection error after acceleration weighting |
|---|---|---|---|---|---|---|
| Daily activity | Motion-subtracted peak (primary) | {{results:dalia/estimator/sub/mae/mean|f1}} | {{results:dalia/estimator/sub/S/mean|s1}} ({{results:dalia/estimator/sub/S/ci|s1}}) | {{results:dalia/estimator/sub/absT|f1}} | {{results:dalia/estimator/sub/primary/mean|s1}} ({{results:dalia/estimator/sub/primary/ci|s1}}) | {{results:dalia/estimator/sub/remedy_accel/absS|f1}} |
| Daily activity | Plain spectral peak | {{results:dalia/estimator/spec/mae/mean|f1}} | {{results:dalia/estimator/spec/S/mean|s1}} ({{results:dalia/estimator/spec/S/ci|s1}}) | {{results:dalia/estimator/spec/absT|f1}} | {{results:dalia/estimator/spec/primary/mean|s1}} ({{results:dalia/estimator/spec/primary/ci|s1}}) | {{results:dalia/estimator/spec/remedy_accel/absS|f1}} |
| Daily activity | Path tracking | {{results:dalia/estimator/track/mae/mean|f1}} | {{results:dalia/estimator/track/S/mean|s1}} ({{results:dalia/estimator/track/S/ci|s1}}) | {{results:dalia/estimator/track/absT|f1}} | {{results:dalia/estimator/track/primary/mean|s1}} ({{results:dalia/estimator/track/primary/ci|s1}}) | {{results:dalia/estimator/track/remedy_accel/absS|f1}} |
| Daily activity | Beat detection | {{results:dalia/estimator/beat/mae/mean|f1}} | {{results:dalia/estimator/beat/S/mean|s1}} ({{results:dalia/estimator/beat/S/ci|s1}}) | {{results:dalia/estimator/beat/absT|f1}} | {{results:dalia/estimator/beat/primary/mean|s1}} ({{results:dalia/estimator/beat/primary/ci|s1}}) | {{results:dalia/estimator/beat/remedy_accel/absS|f1}} |
| Exercise | Motion-subtracted peak (primary) | {{results:wrist/estimator/sub/mae/mean|f1}} | {{results:wrist/estimator/sub/S/mean|s1}} ({{results:wrist/estimator/sub/S/ci|s1}}) | {{results:wrist/estimator/sub/absT|f1}} | {{results:wrist/estimator/sub/primary/mean|s1}} ({{results:wrist/estimator/sub/primary/ci|s1}}) | {{results:wrist/estimator/sub/remedy_accel/absS|f1}} |
| Exercise | Plain spectral peak | {{results:wrist/estimator/spec/mae/mean|f1}} | {{results:wrist/estimator/spec/S/mean|s1}} ({{results:wrist/estimator/spec/S/ci|s1}}) | {{results:wrist/estimator/spec/absT|f1}} | {{results:wrist/estimator/spec/primary/mean|s1}} ({{results:wrist/estimator/spec/primary/ci|s1}}) | {{results:wrist/estimator/spec/remedy_accel/absS|f1}} |
| Exercise | Path tracking | {{results:wrist/estimator/track/mae/mean|f1}} | {{results:wrist/estimator/track/S/mean|s1}} ({{results:wrist/estimator/track/S/ci|s1}}) | {{results:wrist/estimator/track/absT|f1}} | {{results:wrist/estimator/track/primary/mean|s1}} ({{results:wrist/estimator/track/primary/ci|s1}}) | {{results:wrist/estimator/track/remedy_accel/absS|f1}} |
| Exercise | Beat detection | {{results:wrist/estimator/beat/mae/mean|f1}} | {{results:wrist/estimator/beat/S/mean|s1}} ({{results:wrist/estimator/beat/S/ci|s1}}) | {{results:wrist/estimator/beat/absT|f1}} | {{results:wrist/estimator/beat/primary/mean|s1}} ({{results:wrist/estimator/beat/primary/ci|s1}}) | {{results:wrist/estimator/beat/remedy_accel/absS|f1}} |

## S4. Retention level, template correlation, motion-subtracted spectral peak
| Data | Retained, % | Error per window | Absolute selection error | Absolute measurement error | Absolute total error | Primary contrast |
|---|---|---|---|---|---|---|
| Daily activity | 100 | {{curves:dataset=dalia&index=template&estimator=sub&keep=1.0/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=1.0/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=1.0/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=1.0/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=1.0/primary|s1}} |
| Daily activity | 90 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.9/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.9/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.9/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.9/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.9/primary|s1}} |
| Daily activity | 80 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.8/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.8/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.8/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.8/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.8/primary|s1}} |
| Daily activity | 70 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.7/primary|s1}} |
| Daily activity | 60 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.6/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.6/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.6/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.6/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.6/primary|s1}} |
| Daily activity | 50 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.5/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.5/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.5/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.5/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.5/primary|s1}} |
| Daily activity | 40 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.4/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.4/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.4/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.4/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.4/primary|s1}} |
| Daily activity | 30 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.3/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.3/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.3/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.3/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.3/primary|s1}} |
| Daily activity | 20 | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/mae|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/absS|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/absM|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/absT|f1}} | {{curves:dataset=dalia&index=template&estimator=sub&keep=0.2/primary|s1}} |
| Exercise | 100 | {{curves:dataset=wrist&index=template&estimator=sub&keep=1.0/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=1.0/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=1.0/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=1.0/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=1.0/primary|s1}} |
| Exercise | 90 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.9/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.9/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.9/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.9/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.9/primary|s1}} |
| Exercise | 80 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.8/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.8/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.8/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.8/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.8/primary|s1}} |
| Exercise | 70 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.7/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.7/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.7/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.7/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.7/primary|s1}} |
| Exercise | 60 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.6/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.6/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.6/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.6/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.6/primary|s1}} |
| Exercise | 50 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.5/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.5/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.5/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.5/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.5/primary|s1}} |
| Exercise | 40 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.4/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.4/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.4/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.4/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.4/primary|s1}} |
| Exercise | 30 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.3/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.3/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.3/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.3/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.3/primary|s1}} |
| Exercise | 20 | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.2/mae|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.2/absS|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.2/absM|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.2/absT|f1}} | {{curves:dataset=wrist&index=template&estimator=sub&keep=0.2/primary|s1}} |

## S5. Sensitivity analyses
| Data | Analysis | Primary contrast (95% CI) | Selection error (95% CI) |
|---|---|---|---|
| Daily activity | overlapping | {{results:dalia/sensitivity/overlapping/primary/mean|s1}} ({{results:dalia/sensitivity/overlapping/primary/ci|s1}}) | {{results:dalia/sensitivity/overlapping/S/mean|s1}} ({{results:dalia/sensitivity/overlapping/S/ci|s1}}) |
| Daily activity | without development | {{results:dalia/sensitivity/without_development/primary/mean|s1}} ({{results:dalia/sensitivity/without_development/primary/ci|s1}}) | {{results:dalia/sensitivity/without_development/S/mean|s1}} ({{results:dalia/sensitivity/without_development/S/ci|s1}}) |
| Daily activity | without transition | {{results:dalia/sensitivity/without_transition/primary/mean|s1}} ({{results:dalia/sensitivity/without_transition/primary/ci|s1}}) | {{results:dalia/sensitivity/without_transition/S/mean|s1}} ({{results:dalia/sensitivity/without_transition/S/ci|s1}}) |
| Daily activity | offset 2s | {{results:dalia/sensitivity/offset_2s/primary/mean|s1}} ({{results:dalia/sensitivity/offset_2s/primary/ci|s1}}) | {{results:dalia/sensitivity/offset_2s/S/mean|s1}} ({{results:dalia/sensitivity/offset_2s/S/ci|s1}}) |
| Daily activity | offset 4s | {{results:dalia/sensitivity/offset_4s/primary/mean|s1}} ({{results:dalia/sensitivity/offset_4s/primary/ci|s1}}) | {{results:dalia/sensitivity/offset_4s/S/mean|s1}} ({{results:dalia/sensitivity/offset_4s/S/ci|s1}}) |
| Daily activity | offset 6s | {{results:dalia/sensitivity/offset_6s/primary/mean|s1}} ({{results:dalia/sensitivity/offset_6s/primary/ci|s1}}) | {{results:dalia/sensitivity/offset_6s/S/mean|s1}} ({{results:dalia/sensitivity/offset_6s/S/ci|s1}}) |
| Daily activity | reference shift minus 2s | {{results:dalia/sensitivity/reference_shift_minus_2s/primary/mean|s1}} ({{results:dalia/sensitivity/reference_shift_minus_2s/primary/ci|s1}}) | {{results:dalia/sensitivity/reference_shift_minus_2s/S/mean|s1}} ({{results:dalia/sensitivity/reference_shift_minus_2s/S/ci|s1}}) |
| Daily activity | reference shift plus 2s | {{results:dalia/sensitivity/reference_shift_plus_2s/primary/mean|s1}} ({{results:dalia/sensitivity/reference_shift_plus_2s/primary/ci|s1}}) | {{results:dalia/sensitivity/reference_shift_plus_2s/S/mean|s1}} ({{results:dalia/sensitivity/reference_shift_plus_2s/S/ci|s1}}) |
| Exercise | overlapping | {{results:wrist/sensitivity/overlapping/primary/mean|s1}} ({{results:wrist/sensitivity/overlapping/primary/ci|s1}}) | {{results:wrist/sensitivity/overlapping/S/mean|s1}} ({{results:wrist/sensitivity/overlapping/S/ci|s1}}) |
| Exercise | without development | {{results:wrist/sensitivity/without_development/primary/mean|s1}} ({{results:wrist/sensitivity/without_development/primary/ci|s1}}) | {{results:wrist/sensitivity/without_development/S/mean|s1}} ({{results:wrist/sensitivity/without_development/S/ci|s1}}) |
| Exercise | offset 2s | {{results:wrist/sensitivity/offset_2s/primary/mean|s1}} ({{results:wrist/sensitivity/offset_2s/primary/ci|s1}}) | {{results:wrist/sensitivity/offset_2s/S/mean|s1}} ({{results:wrist/sensitivity/offset_2s/S/ci|s1}}) |
| Exercise | offset 4s | {{results:wrist/sensitivity/offset_4s/primary/mean|s1}} ({{results:wrist/sensitivity/offset_4s/primary/ci|s1}}) | {{results:wrist/sensitivity/offset_4s/S/mean|s1}} ({{results:wrist/sensitivity/offset_4s/S/ci|s1}}) |
| Exercise | offset 6s | {{results:wrist/sensitivity/offset_6s/primary/mean|s1}} ({{results:wrist/sensitivity/offset_6s/primary/ci|s1}}) | {{results:wrist/sensitivity/offset_6s/S/mean|s1}} ({{results:wrist/sensitivity/offset_6s/S/ci|s1}}) |
| Exercise | reference shift minus 2s | {{results:wrist/sensitivity/reference_shift_minus_2s/primary/mean|s1}} ({{results:wrist/sensitivity/reference_shift_minus_2s/primary/ci|s1}}) | {{results:wrist/sensitivity/reference_shift_minus_2s/S/mean|s1}} ({{results:wrist/sensitivity/reference_shift_minus_2s/S/ci|s1}}) |
| Exercise | reference shift plus 2s | {{results:wrist/sensitivity/reference_shift_plus_2s/primary/mean|s1}} ({{results:wrist/sensitivity/reference_shift_plus_2s/primary/ci|s1}}) | {{results:wrist/sensitivity/reference_shift_plus_2s/S/mean|s1}} ({{results:wrist/sensitivity/reference_shift_plus_2s/S/ci|s1}}) |

## S6. Retention by activity, template correlation
| Data | Activity | People | Retained, % | ECG heart rate | Acceleration, g | Error per window |
|---|---|---|---|---|---|---|
| Daily activity | cycling | {{results:dalia/activity/template/cycling/people|i}} | {{results:dalia/activity/template/cycling/kept/mean|p0}} | {{results:dalia/activity/template/cycling/ecg|f0}} | {{results:dalia/activity/template/cycling/acc|f2}} | {{results:dalia/activity/template/cycling/mae|f1}} |
| Daily activity | driving | {{results:dalia/activity/template/driving/people|i}} | {{results:dalia/activity/template/driving/kept/mean|p0}} | {{results:dalia/activity/template/driving/ecg|f0}} | {{results:dalia/activity/template/driving/acc|f2}} | {{results:dalia/activity/template/driving/mae|f1}} |
| Daily activity | lunch | {{results:dalia/activity/template/lunch/people|i}} | {{results:dalia/activity/template/lunch/kept/mean|p0}} | {{results:dalia/activity/template/lunch/ecg|f0}} | {{results:dalia/activity/template/lunch/acc|f2}} | {{results:dalia/activity/template/lunch/mae|f1}} |
| Daily activity | sitting | {{results:dalia/activity/template/sitting/people|i}} | {{results:dalia/activity/template/sitting/kept/mean|p0}} | {{results:dalia/activity/template/sitting/ecg|f0}} | {{results:dalia/activity/template/sitting/acc|f2}} | {{results:dalia/activity/template/sitting/mae|f1}} |
| Daily activity | stairs | {{results:dalia/activity/template/stairs/people|i}} | {{results:dalia/activity/template/stairs/kept/mean|p0}} | {{results:dalia/activity/template/stairs/ecg|f0}} | {{results:dalia/activity/template/stairs/acc|f2}} | {{results:dalia/activity/template/stairs/mae|f1}} |
| Daily activity | table soccer | {{results:dalia/activity/template/table_soccer/people|i}} | {{results:dalia/activity/template/table_soccer/kept/mean|p0}} | {{results:dalia/activity/template/table_soccer/ecg|f0}} | {{results:dalia/activity/template/table_soccer/acc|f2}} | {{results:dalia/activity/template/table_soccer/mae|f1}} |
| Daily activity | transition | {{results:dalia/activity/template/transition/people|i}} | {{results:dalia/activity/template/transition/kept/mean|p0}} | {{results:dalia/activity/template/transition/ecg|f0}} | {{results:dalia/activity/template/transition/acc|f2}} | {{results:dalia/activity/template/transition/mae|f1}} |
| Daily activity | walking | {{results:dalia/activity/template/walking/people|i}} | {{results:dalia/activity/template/walking/kept/mean|p0}} | {{results:dalia/activity/template/walking/ecg|f0}} | {{results:dalia/activity/template/walking/acc|f2}} | {{results:dalia/activity/template/walking/mae|f1}} |
| Daily activity | working | {{results:dalia/activity/template/working/people|i}} | {{results:dalia/activity/template/working/kept/mean|p0}} | {{results:dalia/activity/template/working/ecg|f0}} | {{results:dalia/activity/template/working/acc|f2}} | {{results:dalia/activity/template/working/mae|f1}} |
| Exercise | high resistance bike | {{results:wrist/activity/template/high_resistance_bike/people|i}} | {{results:wrist/activity/template/high_resistance_bike/kept/mean|p0}} | {{results:wrist/activity/template/high_resistance_bike/ecg|f0}} | {{results:wrist/activity/template/high_resistance_bike/acc|f2}} | {{results:wrist/activity/template/high_resistance_bike/mae|f1}} |
| Exercise | low resistance bike | {{results:wrist/activity/template/low_resistance_bike/people|i}} | {{results:wrist/activity/template/low_resistance_bike/kept/mean|p0}} | {{results:wrist/activity/template/low_resistance_bike/ecg|f0}} | {{results:wrist/activity/template/low_resistance_bike/acc|f2}} | {{results:wrist/activity/template/low_resistance_bike/mae|f1}} |
| Exercise | run | {{results:wrist/activity/template/run/people|i}} | {{results:wrist/activity/template/run/kept/mean|p0}} | {{results:wrist/activity/template/run/ecg|f0}} | {{results:wrist/activity/template/run/acc|f2}} | {{results:wrist/activity/template/run/mae|f1}} |
| Exercise | walk | {{results:wrist/activity/template/walk/people|i}} | {{results:wrist/activity/template/walk/kept/mean|p0}} | {{results:wrist/activity/template/walk/ecg|f0}} | {{results:wrist/activity/template/walk/acc|f2}} | {{results:wrist/activity/template/walk/mae|f1}} |
=== 11_Submission/cover_letter.md
[DATE]

Dear Editors,

Please consider "Discarding poor-quality wrist PPG makes heart-rate readings more accurate and session averages less representative" as an original research article.

Wearable studies commonly report heart-rate accuracy after poor signals are removed. Using two open datasets with continuous ECG, we asked whether the remaining data still represent the person. In 15 people during daily activities, keeping the best half of the windows halved the error per window but did not clearly improve the session average compared with random deletion ({{results:dalia/primary/primary/mean|s1}} bpm, 95% CI {{results:dalia/primary/primary/ci|s1}}). True heart rate in the retained windows differed from the session average by {{results:dalia/primary/S/mean|s1}} bpm, in the same direction in everyone. Weighting by acceleration removed most of this shift. A second, exercise dataset of eight people was inconclusive.

The samples are small and the manuscript says so. The data are public and de-identified. An AI system was used extensively, as described in the manuscript. [AUTHOR TO CONFIRM: personal verification, originality, no concurrent submission, competing interests.]

Sincerely,
Naman Baraya
[AUTHOR TO COMPLETE AND SIGN]
=== 11_Submission/reporting_checklist.md
# Reporting checklist
Based on the main items of STROBE for observational studies, adapted to a reanalysis of sensor data. The official form must be completed by the author.

| Item | Where | State |
|---|---|---|
| Design and data source in title or abstract | Abstract | Done |
| Objectives | Introduction | Done |
| Setting, participants, recording | Methods, Data | Done; recruitment is described by the original authors |
| Outcomes and definitions | Methods, Errors and outcomes | Done |
| Reference standard | Methods; Data provenance | Done |
| Study size | Methods; Limitations | Fixed by the available data; no calculation |
| Statistical methods, unit of analysis | Methods | Done |
| Missing data | It is the subject; windows without reference: none | Done |
| Participant characteristics | Methods | Partial: age and sex only |
| Main results with precision | Table 1, Figure 2 | Done |
| Sensitivity and post hoc analyses labelled | Results; Protocol | Done |
| Limitations, generalisability | Discussion | Done |
| Funding | Statement | Author |
