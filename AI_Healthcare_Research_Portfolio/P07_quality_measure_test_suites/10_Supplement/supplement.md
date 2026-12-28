# Supplement

## S1. Sensitivity analyses: faults detected, %
| Strategy | Systematic | Realistic | Systematic, unwitnessed counted as missed | Realistic, unwitnessed counted as missed |
|---|---|---|---|---|
| Constructed | 97.2 | 91.8 | 92.2 | 90.2 |
| Hybrid | 92.9 | 80.7 | 88.1 | 79.3 |
| Random records near limits | 79.8 | 65.8 | 75.7 | 64.6 |
| Random Synthea, eligible | 58.2 | 37.3 | 55.2 | 36.6 |
| Random Synthea | 50.5 | 24.5 | 47.9 | 24.1 |
| Whole Synthea population | 80.9 | 59.1 | 76.7 | 58.0 |

## S2. Unwitnessed systematic faults
Of 27, 20 alter how a 29 February birthday is handled in measures whose age is taken on 31 December, where it makes no difference. The remainder are listed in `systematic_unwitnessed.csv`.

## S3. Data files
By operator: `systematic_by_operator.csv`. By error type: `heldout_by_category.csv`. By fault: `systematic_faults.csv`, `heldout_faults.csv`. Detection by test size: `systematic_curves.csv`, `heldout_curves.csv`.

The specification of all six measures is in `04_Code/SPECIFICATION.md`.
