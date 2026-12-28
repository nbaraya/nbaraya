# P14 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered.

## Seen before writing
Numbers of ECGs per patient, intervals between ECGs, superclass-combination counts, missingness, device and site counts. One model was fitted to *random* labels, for timing only. No model had been fitted to real labels and no uncertainty or referral result had been seen.

## Question
When a medical AI refers its least certain cases to a clinician, do the same patients get referred every time? If so, how much is explained by what is wrong with them, are they the patients the model gets wrong, and can a simple patient-aware rule change it?

## Data
PTB-XL 1.0.3 (21,799 ECGs, 18,869 patients; 2,111 with >=2 ECGs) with 12SL features from PTB-XL+ 1.0.1 (all 782 columns, as supplied). All ECGs eligible. Order within patient: recording date, then ECG ID.
**Task (binary):** ECG not normal, i.e. y=0 if the set of diagnostic superclasses is exactly {NORM}, otherwise 1 (any likelihood). ECGs without a superclass (411) therefore count as not normal; sensitivity analysis drops them.

## Models
Out-of-fold predictions over the ten patient-disjoint strat_folds (train 9, predict 1), so each patient is predicted once by a model that never saw them.
Primary: LightGBM, fixed (300 trees, learning rate 0.05, 15 leaves, min 50 per leaf, subsample 0.8, feature fraction 0.3). No tuning. Decision threshold 0.5.
Robustness: L2 logistic regression (median imputation, standardised, clipped at 5 SD, C=0.01). Multi-label LightGBM on five superclasses.

## Uncertainty scores (higher = refer)
1. **Primary: margin**, -|p-0.5|.
2. Ensemble disagreement: SD of probability over 10 LightGBMs, each fitted to a patient-level bootstrap of the training folds.
3. Conformal: class-conditional conformal p-values calibrated on the other nine folds' out-of-fold scores; score = smaller of the two p-values. Referring the top x% is the same as referring ECGs whose prediction set contains both classes at the level where x% do.
4. Multi-label conformal set size: for five superclasses, per-label class-conditional sets at 90% coverage; score = number of labels whose set is ambiguous or empty; ties broken by random number (fixed seed).
5. Logistic margin.

## Referral rule
Refer the top 20% of all 21,799 ECGs by score (primary rate). Secondary: 5, 10, 30, 40%.

## Primary outcome
Among patients with >=2 ECGs: observed proportion with **all** ECGs referred, minus the expected proportion if the same number of ECGs were referred at random from all ECGs. Expected value is analytic (hypergeometric) for each patient's own number of ECGs, then averaged, which standardises for number of recordings.
Hypothesis: excess > 0. Minimum meaningful excess: 3 percentage points. 95% percentile CI from 2,000 patient bootstraps (all patients resampled; referral threshold and rates re-derived; models fixed).

## Key secondary: what explains the excess
The expectation is recomputed under random allocation *within strata*, as the product over a patient's ECGs of the referral rate in that ECG's stratum, estimated from other patients only (leave-patient-out, shrunk to the parent stratum with weight 20):
- S1 recording-count group (1, 2, 3, >=4): removes the fact that repeat patients may be referred more overall
- S2 + true binary label
- S3 + exact superclass combination (label complexity)
- S4 + age band (<50, 50-64, 65-79, >=80; age 300 = de-identified >89)
- S5 cross-fitted ridge logistic model of referral on: recording-count group, all SCP codes, number of superclasses, age band, sex, site, device, signal-quality flags, pacemaker, human validation. Fixed predictions in the bootstrap.
"Share explained" = 1 - residual excess / primary excess. S5 residual is persistence not captured by the recorded data; it is not proof of a patient-specific cause.

## Other secondary outcomes
- Time: first two ECGs per patient. P(second referred | first referred) versus P(second referred | first not referred), and their difference, by gap (<1 day, 1-7, 8-30, 31-365, >365 days). Excess repeated after keeping only ECGs >=24 h apart.
- Label change: the same split by whether superclass set changed.
- Warranted? Error rate of the model on ECGs of patients always, sometimes and never referred; among always-referred patients, proportion for whom the model was right on every ECG. Share of patients with every ECG misclassified, versus chance.
- Model idiosyncrasy: excess when each ECG of a patient is scored by a different bootstrap member (margin score).
- Reviewer view: number of distinct patients per 100 referred ECGs versus random referral; workload when a repeat review costs 0.25, 0.5 or 1 of a first review (assumed values, not data).
- Subgroups (sex; age <65/>=65): descriptive.

## Policies (all refer 20% of all ECGs; threshold solved for each)
Assume the reviewer gives the reference label (optimistic). Processed in time order within patient.
- A: margin (standard).
- B0: model updated with its own previous probability for that patient (no human input).
- B: model updated with the clinician's label from the patient's most recent *referred* ECG, when there is one.
- C: cap; a patient already referred once is not referred again.
B0 and B use logistic updates fitted on patients in the other nine folds: logit(current p) plus previous logit (B0), or plus the most recent label coded +1/-1 (B; fitted on all patients with a previous ECG, using its label whether or not it was referred). ECGs without the extra information keep the original p.
Outcomes among repeat patients: always-referred proportion, and residual error (errors on ECGs not referred / all ECGs). Differences from A with patient bootstrap CI (thresholds fixed).

## Multiplicity
One primary contrast. All else is descriptive with intervals.

## Known limitations
One archive (1989-1996); repeat patients are selected and few recordings each; feature-based rather than waveform model; reference labels partly derived from automated statements; earlier statements may have influenced later ones; no reviewer or outcome data.

## Deviations and additions (2026-12-28, after seeing results)
1. Repeat patients turned out to be referred *less* often than single-recording patients, so "share explained" relative to the primary excess is negative or near zero for S1-S4. Added (post hoc) the share explained relative to the S1 residual. The protocol-defined version is still reported.
2. Added post hoc: Spearman correlation of the margin between first two ECGs; calibration of the S5 model in repeat patients; counts of predictions and referrals changed by policy B (because A and B had identical net counts, which was checked and is a coincidence of offsetting changes).
3. Intervals for the three ECG-exclusion sensitivity analyses hold the threshold fixed.
No primary definition was changed.
