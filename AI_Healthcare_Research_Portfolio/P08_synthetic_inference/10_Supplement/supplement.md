# Supplement
All values are coverage in percent with 1,000 synthetic records per real person unless stated.

## S1. The 24 subgroup comparisons
| Generator | Real people | Real sample, mean (minimum) | Ratio, mean (minimum) | Label, mean (minimum) | Conservative label, mean (minimum) |
|---|---|---|---|---|---|
| Sequential trees | 500 | 92.5 (78.2) | 95.3 (91.9) | 97.0 (93.4) | 99.3 (96.0) |
| Sequential trees | 1,000 | 93.9 (88.9) | 95.1 (92.3) | 96.5 (93.6) | 99.3 (97.4) |
| Sequential trees | 5,000 | 94.7 (92.5) | 94.0 (91.5) | 94.8 (92.6) | 98.4 (97.4) |
| Logistic regression | 500 | 92.5 (78.2) | 97.9 (92.6) | 98.0 (92.7) | 99.2 (96.1) |
| Logistic regression | 1,000 | 94.2 (90.1) | 96.8 (79.7) | 96.9 (80.4) | 98.6 (90.6) |
| Logistic regression | 5,000 | 94.7 (92.5) | 81.2 (1.7) | 82.0 (2.1) | 89.1 (9.5) |
| Chow-Liu tree | 500 | 92.5 (78.2) | 88.2 (20.2) | 99.4 (94.1) | 100.0 (99.8) |
| Chow-Liu tree | 1,000 | 94.2 (90.1) | 76.0 (2.2) | 97.9 (80.8) | 100.0 (99.6) |
| Chow-Liu tree | 5,000 | 94.7 (92.5) | 50.2 (0.0) | 93.7 (40.8) | 99.6 (96.8) |
| Adversarial forest | 500 | 92.5 (78.2) | 98.6 (95.0) | 99.0 (96.4) | 99.8 (99.3) |
| Adversarial forest | 1,000 | 94.2 (90.1) | 97.9 (94.2) | 98.4 (95.6) | 99.7 (99.1) |
| Adversarial forest | 5,000 | 94.7 (92.5) | 95.8 (93.6) | 96.3 (94.1) | 98.8 (97.6) |

## S2. Custodian-side remedies, 1,000 real people
| Generator | Comparison | Raghunathan's rule | Large-sample rule | Bootstrap | Bootstrap, bias-corrected |
|---|---|---|---|---|---|
| Sequential trees | Primary | 95.6 | 94.9 | 95.8 | 95.0 |
| | Subgroups, mean | 96.8 | 96.8 | 96.0 | 90.8 |
| Logistic regression | Primary | 96.1 | 96.1 | 95.9 | 95.0 |
| | Subgroups, mean | 87.3 | 96.6 | 85.2 | 84.6 |
| Chow-Liu tree | Primary | 59.3 | 29.9 | 41.6 | 23.7 |
| | Subgroups, mean | 30.3 | 80.7 | 24.4 | 20.1 |
| Adversarial forest | Primary | 97.5 | 96.5 | 93.0 | 92.0 |
| | Subgroups, mean | 94.1 | 97.6 | 93.9 | 93.1 |

Repetitions: 200 (rules) and 100 (bootstrap) for the adversarial forest; 1,000 for the others, except 2,500 for rules with sequential trees.

## S3. No true difference (hypertension by coin flip), 1,000 real people: significant results, %
| Generator | Real sample | Untreated, ratio 1 | Untreated, ratio 1,000 | Ratio | Label |
|---|---|---|---|---|---|
| Sequential trees | 5.2 | 17.8 | 94.9 | 5.9 | 3.8 |
| Logistic regression | 5.1 | 17.5 | 94.8 | 5.0 | 4.9 |
| Chow-Liu tree | 5.1 | 7.5 | 52.6 | 2.9 | 0.0 |
| Adversarial forest | 5.1 | 15.7 | 94.0 | 3.5 | 2.9 |

## S4. Rare outcome (macroalbuminuria by diabetes), 1,000 real people
| Generator | Real sample | Ratio | Label | Conservative label |
|---|---|---|---|---|
| Sequential trees | 93.0 | 91.4 | 93.1 | 96.9 |
| Logistic regression | 92.6 | 92.8 | 93.0 | 95.6 |
| Chow-Liu tree | 92.6 | 74.2 | 78.5 | 91.2 |
| Adversarial forest | 92.6 | 87.4 | 88.4 | 94.4 |

## S5. Formulas
The estimate from m = rn synthetic records has untreated variance V. If the generator reproduces the real sample's information, the estimate varies around the truth with variance of about V(1 + r): V for the synthetic draw and rV for the real sample of size n. If the squared gap between generator and real estimate averages d² real-sample variances, adding it gives V(1 + r(1 + d²)). This treats the gap as random, with the same average size for every comparison, and as unrelated to the sampling error. The study shows cases where the first two assumptions are wrong.

## S6. Empty groups
Estimates that could not be calculated because a group was empty were counted as non-coverage. This occurred in at most 0.8% of repetitions for any comparison, method and ratio with 1,000 or more real people, and in at most 19.5% with 500.
