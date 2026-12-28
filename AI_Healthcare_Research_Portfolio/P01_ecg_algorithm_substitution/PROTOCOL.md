# P01 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered.

## Seen before writing
Feasibility on strat_folds 1-8 only: missingness, medians, cross-algorithm rank correlations, class prevalence (prevalence was also printed for folds 9-10). No model had been fitted.

## Question
If the ECG is unchanged but the software that measures it is replaced, how often does a frozen prediction model change its decision?

## Data
PTB-XL 1.0.3 (21,799 ten-second 12-lead ECGs, 18,869 patients) with PTB-XL+ 1.0.1 features from GE Marquette 12SL, University of Glasgow (Uni-G) and ECGDeli. Eligible: ECG present in all three files. Split: PTB-XL patient-disjoint strat_fold; 1-8 train, 9 calibration/threshold, 10 test.
Labels: five diagnostic superclasses (NORM, MI, STTC, CD, HYP) from the PTB-XL cardiologist statements, any likelihood >=0 as in the standard benchmark. ECGs with no superclass statement count as negative (sensitivity analysis: excluded).

## Features
Published PTB-XL+ harmonised names and units, used as supplied.
- Commercial set (12SL, Uni-G): RR, PR, P duration, QRS duration, QT (global); P and T frontal axes as sine and cosine; P, Q, R, S, ST(J), T amplitude in 12 leads.
- Three-way set (adds ECGDeli): the same without axes and ST.
ECGDeli "global" intervals are maxima across leads, so they share a name but not a definition. ECGDeli is therefore a stress case, never the primary comparison.

## Models
Primary: LightGBM, fixed hyperparameters (400 trees, learning rate 0.03, 15 leaves, min 50 per leaf, subsample 0.8, feature fraction 0.5). Secondary: L2 logistic regression (standardised, training-median imputation). No tuning.
Threshold: score giving 90% specificity on fold 9 with the source algorithm.

## Primary outcome
Substitution flip rate: proportion of fold-10 ECGs whose thresholded classification changes when features from the source algorithm are replaced by those from the other commercial algorithm, model and threshold frozen; averaged over five labels and both directions.
**Primary contrast:** substitution flip rate minus refit flip rate (negative control: change in classification when the same source features are scored by a model refitted on a patient-level bootstrap of the training data, threshold re-derived; mean of 20 refits).
Hypothesis: excess > 0. Minimum meaningful excess: 2 percentage points. 95% CI: 2,000 patient-cluster bootstrap resamples of fold 10, models held fixed.

## Secondary outcomes
AUROC, average precision, Brier score, calibration intercept/slope, sensitivity, specificity under native and substituted features; net versus gross reclassification; correctness of flips; flips among true positives; subgroups (sex, age <65/>=65; conduction disease); one-feature-group-at-a-time substitution; conventional criteria (QRS >=120 ms, PR >200 ms, Bazett QTc >=460/500 ms, Sokolow-Lyon >=3.5 mV); 90%-sensitivity threshold.
Mitigations, fitted on fold 9: (a) threshold re-derivation, (b) logistic score recalibration, (c) unpaired per-feature quantile mapping, (d) paired per-feature linear mapping, (e) training on both algorithms' measurements (folds 1-8). Each judged on flips, AUROC and calibration.
Stability: all ten folds rotated as test fold.

## Multiplicity
One primary contrast. All else is descriptive with intervals and no claims of significance.

## Known limitations
One recording archive and era; three algorithms; versions fixed by PTB-XL+; PTB-XL labels were partly informed by automated statements; no patient outcomes.

## Deviations and additions (2026-12-28, after results were seen)
1. **Harmonised-definition analysis added** after independent verification showed that `P_Amp`/`T_Amp` can denote different phases of a biphasic wave in the two commercial programs, and that Uni-G reports a PR interval in ECGs where 12SL reports none. The primary analysis is unchanged and still reported first.
2. Conventional criteria are now computed only where both programs reported the measurement. The first version counted a missing value as "not met", which inflated discordance (PR 7.1% to 4.3%; QTc >=460 ms 8.7% to 8.4%; >=500 ms 2.9% to 2.7%).
3. Post hoc: refit comparator for "any of five labels", flips by distance from threshold, interval for the joint-training effect.
4. Two failed runs (memory; scoring of NaN rows) produced no results; fixes did not alter the analysis.
5. Rotation check uses 2 refits per fold, not 20, for compute reasons.
