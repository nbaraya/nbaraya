# P02 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered.

## Decision after the literature check: PROCEED
No study was found that measures how quality filtering shifts a person's session heart rate, separately from measurement error, against random deletion and a complete ECG reference. Closest: a 2026 letter on the same PPG-DaLiA data (10.1109/lsens.2026.3760465) that compares accuracy and time coverage of quality checks, and studies of missing data and heart-rate variability (10.3390/s22155774, 10.2196/53645).

## Seen before writing (feasibility)
Two of 15 PPG-DaLiA participants (S1, S2) and one of 8 exercise participants (s1) were used to write and debug the code. For them I had seen: mean reference heart rate, movement and template-rule failures by activity; mean absolute error of each estimator overall and in the better half by each index; the effect of trace polarity (the raw trace had to be inverted); and time alignment. So the direction of selection (poor windows concentrate in active, high-heart-rate periods) was expected from S1 and S2. No session-mean error, selection error or comparison with random deletion had been computed for anyone. The other 20 participants' signals had not been processed beyond file extraction and header checks. All participants enter the main analysis; a sensitivity analysis leaves these three out.

## Data
PPG-DaLiA (15 people, about 2.5 h each of near-daily activity, CC BY 4.0) is the main dataset. Wrist PPG During Exercise 1.0.0 (8 people, 1 to 3 exercise records each, joined into one "session", ODC-BY 1.0) is a second, separately analysed dataset. The two are never pooled.

## Windows
8 seconds. The main analysis uses consecutive, non-overlapping windows. Overlapping 2-second steps (the usual convention) are a sensitivity analysis. Reference: mean instantaneous ECG heart rate in the same window (PPG-DaLiA's own labels; the same calculation from the supplied R peaks in the exercise data).

## Estimators
1. **Primary: motion-subtracted spectral peak** (scaled acceleration spectrum subtracted from scaled PPG spectrum, 40 to 190 bpm, each window independent). 2. Plain spectral peak. 3. Spectral path tracking over the whole recording (Viterbi). 4. Beat detection, median interval.

## Quality indices
1. **Primary: template correlation with plausibility rules** (Orphanidou 2015), used as a ranking. 2. Skewness (Elgendi 2016). 3. Spectral purity (power within 0.25 Hz of the main peak as a share of 0.4 to 4 Hz). 4. Low acceleration. 5. An oracle that drops the windows with the largest true error, to show what a perfect detector of measurement error would do. Perfusion index cannot be computed: the Empatica trace has no steady component.

## Filtering
Within each person keep the best 100, 90, ... 20% of windows. **Primary level: 50%.** Ties broken at random (fixed seed).

## Definitions, for person i
Selection error S = mean ECG in retained windows minus mean ECG in all windows. Measurement error M = mean PPG estimate minus mean ECG in retained windows. Total error T = S + M = mean PPG estimate in retained windows minus mean ECG in all windows.

## Primary outcome
|T| after filtering minus the mean of |T| over 2,000 random deletions of the same number of windows (primary index, estimator and level; PPG-DaLiA). Negative means filtering helped the session mean. Summary: mean over participants, 95% t interval, exact sign-flip permutation test, all participants shown. **Key secondary:** S itself (its expectation under random deletion is zero). A mean shift of 3 bpm is taken as meaningful; this is a judgement, not a standard.

## Other secondary outcomes
Mean absolute error in retained windows (what is usually reported); all indices, estimators and retention levels; peak (highest window) and time at or above 100 bpm in the retained reference, against random deletion; retention by activity; split of S into between-activity and within-activity parts; circular shifts of the retention pattern, which keep gaps as long as the real ones, as a harder comparison; one threshold for all people (pooled median, and the published cut-off of 0.86 with rules) with coverage by person; the remedies: weighting retained windows back to the session's mix of activities, or to fifths of the person's own acceleration level.

## Sensitivity analyses
Overlapping windows; the other three window offsets; leaving out S1, S2 and s1; leaving out transition periods; reference shifted by 2 seconds either way.

## Limits stated in advance
Fifteen and eight people, mostly young and healthy; intervals will be wide and the exact test in eight people cannot go below p = 0.008. Simple estimators, not a commercial device's. One recording per person. Only the primary contrast is confirmatory in spirit; no multiplicity correction is applied to the rest.

## Deviations and additions (2026-12-28, after results were seen)
1. No change to the primary outcome, index, estimator or retention level. v1.0 is kept unchanged in `02_Protocol/`. The definitive run started after the protocol file was written, but the file had not yet been committed to git by the lead at that moment.
2. Post hoc (`04_Code/04_posthoc.py`): reference heart rate of discarded versus retained windows; the same comparison within tenths of the person's own movement; signed change in measurement error; total error after weighting compared with no filtering; leave-one-participant-out ranges; counts of participants whose window error fell while their session mean got worse.
3. The comparison of the supplied ECG labels with rates recalculated from the supplied R peaks was changed from a mean difference to the share within 0.5 bpm, because doubled R-peak entries in two recordings give infinite rates. The supplied labels are used throughout.
4. In the exercise data the estimators failed badly (mean error over 40 bpm for the primary one). The spectrograms of all 19 records were inspected: ECG and PPG were aligned where the pulse was visible, and the PPG was dominated by movement. No record was removed and nothing was retuned.
