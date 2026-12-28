# Supplement

## S1. All ways of training, both models
Readmitted patients found, %, flags for 10% of encounters, with the difference from encounter weighting in percentage points (95% CI).

| Model | Training | Repeated flags | Difference | One flag | Difference |
|---|---|---|---|---|---|
| Logistic | Encounter | 20.4 | reference | 23.0 | reference |
| Logistic | Equal | 20.3 | −0.1 (−0.4 to 0.2) | 22.9 | −0.1 (−0.5 to 0.3) |
| Logistic | Capped at 2 | 20.9 | 0.5 (0.3 to 0.8) | 23.1 | 0.1 (−0.3 to 0.4) |
| Logistic | One random encounter | 20.2 | −0.2 (−0.5 to 0.1) | 22.7 | −0.3 (−0.7 to 0.0) |
| Logistic | Average of 20 such models | 20.3 | −0.1 (−0.4 to 0.2) | 22.9 | −0.1 (−0.5 to 0.3) |
| Logistic | Random intercept | 20.6 | 0.2 (0.1 to 0.4) | 23.2 | 0.2 (−0.0 to 0.3) |
| Logistic | First encounter only | 20.4 | 0.1 (−0.2 to 0.3) | 23.2 | 0.2 (−0.2 to 0.5) |
| Logistic | Readmitted patients once (exploratory) | 21.7 | 1.3 (0.7 to 1.9) | 23.1 | 0.1 (−0.4 to 0.7) |
| Boosting | Encounter | 20.5 | reference | 23.9 | reference |
| Boosting | Equal | 20.4 | −0.1 (−0.4 to 0.3) | 23.4 | −0.5 (−0.9 to −0.2) |
| Boosting | Capped at 2 | 21.1 | 0.6 (0.3 to 0.8) | 24.0 | 0.1 (−0.2 to 0.4) |
| Boosting | One random encounter | 20.0 | −0.4 (−0.8 to −0.1) | 23.2 | −0.7 (−1.1 to −0.4) |
| Boosting | First encounter only | 20.1 | −0.4 (−0.7 to −0.1) | 23.4 | −0.6 (−1.0 to −0.1) |
| Boosting | Readmitted patients once (exploratory) | 22.1 | 1.7 (1.1 to 2.2) | 24.0 | 0.1 (−0.5 to 0.6) |

## S2. Sensitivity analyses
Equal minus encounter weighting, and one-flag minus repeated-flag policy with encounter weights; percentage points (95% CI).

| Analysis | Equal minus encounter, repeated flags | Equal minus encounter, one flag | One flag minus repeated flags |
|---|---|---|---|
| Main, logistic | −0.1 (−0.4 to 0.2) | −0.1 (−0.5 to 0.3) | 2.6 (1.9 to 3.3) |
| Main, boosting | −0.1 (−0.4 to 0.3) | −0.5 (−0.9 to −0.2) | 3.5 (2.8 to 4.1) |
| Budget 5%, logistic | 0.1 (−0.2 to 0.3) | −0.3 (−0.6 to 0.1) | 2.7 (2.2 to 3.3) |
| Budget 20%, logistic | 0.2 (−0.1 to 0.6) | 0.1 (−0.4 to 0.6) | 2.5 (1.6 to 3.4) |
| Budget 5%, boosting | −0.3 (−0.7 to −0.0) | −0.1 (−0.5 to 0.2) | 2.2 (1.7 to 2.8) |
| Budget 20%, boosting | −0.3 (−0.6 to 0.1) | −0.6 (−1.0 to −0.2) | 3.1 (2.2 to 4.0) |
| No prior-year counts, logistic | 0.5 (−0.0 to 0.9) | 0.3 (−0.3 to 0.8) | 0.8 (0.4 to 1.1) |
| No prior-year counts, boosting | 0.0 (−0.4 to 0.6) | −0.0 (−0.6 to 0.5) | 0.8 (0.5 to 1.1) |
| Death and hospice kept, logistic | 0.1 (−0.3 to 0.3) | −0.0 (−0.4 to 0.4) | 2.6 (1.9 to 3.3) |
| Identities shuffled, logistic (negative control) | −0.0 (−0.2 to 0.1) | −0.1 (−0.2 to 0.1) | −0.1 (−0.3 to 0.1) |
| Identities shuffled, boosting (negative control) | −0.1 (−0.3 to 0.0) | −0.2 (−0.3 to 0.0) | −0.0 (−0.2 to 0.2) |
| Encounter order shuffled within patients | not affected | 0.2 (−0.1 to 0.5) | −0.4 (−1.0 to 0.2) |

## S3. Results by number of encounters, logistic regression
Readmitted patients found, % (95% CI).

| Encounters | Encounter weights, repeated flags | Equal weights, repeated flags | Encounter weights, one flag | Equal weights, one flag |
|---|---|---|---|---|
| 1 | 16.3 (14.7 to 18.0) | 17.5 (15.8 to 19.1) | 24.1 (22.3 to 25.9) | 25.7 (23.8 to 27.4) |
| 2 | 12.7 (11.3 to 13.9) | 12.7 (11.3 to 13.9) | 17.2 (15.8 to 18.7) | 16.8 (15.4 to 18.3) |
| 3 to 4 | 18.4 (16.7 to 20.0) | 17.7 (16.1 to 19.3) | 23.7 (22.0 to 25.6) | 23.4 (21.7 to 25.2) |
| 5 or more | 50.1 (47.5 to 52.7) | 48.3 (45.6 to 51.0) | 33.6 (31.0 to 36.3) | 31.3 (28.7 to 34.1) |

## S4. Observed divided by expected readmissions by number of encounters
Repeats of cross-validation averaged; no intervals.

| Model | Training | 1 | 2 | 3 to 4 | 5 or more | All |
|---|---|---|---|---|---|---|
| Logistic | Encounter | 0.47 | 1.33 | 1.46 | 1.46 | 1.00 |
| Logistic | Equal | 0.65 | 1.72 | 1.83 | 1.74 | 1.31 |
| Boosting | Encounter | 0.46 | 1.31 | 1.47 | 1.50 | 1.00 |
| Boosting | Equal | 0.65 | 1.71 | 1.85 | 1.79 | 1.32 |

## S5. One flag at the highest-scoring encounter (needs hindsight)
Flagging each patient's highest-scoring encounter found 18.3% of readmitted patients, less than either usable policy, because the highest score is often at the last recorded encounter, which is rarely followed by a readmission.

## S6. Refitted bootstrap (*post hoc*, 60 samples)
| Contrast | Points | Interval, models fixed | Interval with refitting |
|---|---|---|---|
| Equal minus encounter, repeated flags | −0.14 | −0.40 to 0.18 | −0.73 to 0.46 |
| One flag minus repeated flags | 2.62 | 1.93 to 3.34 | 1.53 to 3.70 |
| Equal minus encounter, one flag | −0.13 | −0.50 to 0.25 | −0.75 to 0.48 |

Refitted intervals are the estimate plus or minus 1.96 bootstrap standard deviations.

## S7. Simulation
Predictors x1 to x3 are standard normal. The patient's hidden effect u is standard normal and adds 0.8u to the log-odds in S1 to S3. S0 and S1: both x1 and x2 have coefficient 0.7. S2 and S3: x1 (coefficient 1) matters only in frequent attenders and x2 only in others. The intercept is −2.6. Training and test sets have 12,000 patients each. An earlier version of S2 did not favour equal weighting and was changed before the protocol was written.

| Scenario | Policy | Encounter, % | Equal, % | Difference (95% interval of the mean) |
|---|---|---|---|---|
| S0 | Repeated flags | 32.8 | 32.8 | −0.01 (−0.04 to 0.02) |
| S0 | One flag | 32.7 | 32.7 | −0.00 (−0.03 to 0.03) |
| S1 | Repeated flags | 31.9 | 31.9 | −0.01 (−0.04 to 0.02) |
| S1 | One flag | 32.2 | 32.2 | 0.00 (−0.02 to 0.03) |
| S2 | Repeated flags | 30.2 | 29.2 | −1.02 (−1.26 to −0.79) |
| S2 | One flag | 30.1 | 34.0 | 3.84 (3.62 to 4.06) |
| S3 | Repeated flags | 28.9 | 25.4 | −3.50 (−3.68 to −3.33) |
| S3 | One flag | 28.5 | 26.7 | −1.88 (−2.07 to −1.68) |

Predicted risk under equal weighting was 1.00 of the observed rate in S0 and 0.80 in S1.
## S8. Patient-averaged sensitivity and calibration slope, logistic regression
Patient-averaged sensitivity is the mean, over readmitted patients, of the proportion of their positive encounters that were flagged. No intervals were computed.

| Training | Patient-averaged sensitivity, repeated flags, % | One flag, % | Slope per encounter | Slope per patient |
|---|---|---|---|---|
| Encounter | 16.8 | 18.3 | 0.96 | 1.16 |
| Equal | 16.7 | 18.2 | 0.78 | 0.96 |
