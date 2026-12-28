# Supplement

## S1. Software and settings
LightGBM: 400 trees, learning rate 0.03, 15 leaves, at least 50 ECGs per leaf, subsample 0.8, feature fraction 0.5. Logistic regression: L2 penalty, standardised inputs, training-median imputation. No tuning.

## S2. Independent re-analysis
A separate implementation gave an excess of 2.43 percentage points (95% CI 2.11 to 2.75), against 2.34 (1.99 to 2.69) in the main analysis. Substituting a program for itself changed no decisions; shuffling measurements between patients changed 39%.

## S3. Harmonised definitions
| | Main definition | Harmonised |
|---|---|---|
| Changed by substitution, % | 5.5 (5.1 to 5.9) | 5.1 (4.7 to 5.5) |
| Changed by refitting, % | 3.2 (3.0 to 3.3) | 3.1 (2.9 to 3.3) |
| Excess, points | 2.3 (2.0 to 2.7) | 2.0 (1.7 to 2.3) |
| AUROC, original | 0.927 | 0.928 |
| AUROC, replaced | 0.923 | 0.924 |

Each P and T wave was described in both programs by its largest positive and largest negative phase. P-dependent intervals and axes were removed from both programs when either omitted the PR interval. 12SL secondary T-wave amplitudes are released in microvolts and were converted to millivolts.

## S4. Data files
All results by diagnosis, direction, model and remedy: `variants.csv`. Rotation over ten folds: `rotation.csv`. Agreement for each measurement: `agreement.csv`.
