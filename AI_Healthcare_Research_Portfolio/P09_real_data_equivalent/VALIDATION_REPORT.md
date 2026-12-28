# Validation report
**Who checked.** The same AI system that did the study wrote the second program. This is not verification by a second person, and none exists.

| Check | Result |
|---|---|
| Constructed cases: known curves, bounds, generators, shuffled outcomes, faulty inputs | 27 of 27 pass |
| Primary estimates recalculated from saved predictions | Largest difference below 0.01 patients |
| Interval limits, exact AUROC bootstrap (200 replicates) against first-order form (1,000) | Largest difference 20 patients |
| Logistic models refitted with scikit-learn | 30 per dataset; largest AUROC difference below 0.00001 |

**Logistic cells rebuilt with another generator and other folds (*n* = 500)**

| | Change in AUROC, study | Second program (standard error) |
|---|---|---|
| ICU, full weight | +0.0027 | +0.0015 (0.0016) |
| ICU, weight 0.1 | +0.0064 | +0.0072 (0.0006) |
| Diabetes, full weight | +0.0005 | −0.0018 (0.0016) |
| Diabetes, weight 0.1 | +0.0046 | +0.0031 (0.0008) |

**First failures.** Two constructed cases failed when first run, and the tests, not the study code, were changed. (1) A perfectly flat curve was expected to merge into one point; rounding can leave equal points separate. The bounds are still correct, and no real curve had ties. (2) The shuffled-outcome test used one shuffle, which can fall on either side of 0.5 by chance; it now averages 100.

**Not checked independently:** data preparation, boosted models beyond recalculating their AUROC, the copula and SMOTE, log loss, the post hoc script, figures.
