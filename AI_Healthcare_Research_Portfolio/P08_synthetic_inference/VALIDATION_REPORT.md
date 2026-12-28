# Validation report
**Who checked.** The same AI system that did the study wrote the checking programs and knew the results. This is not verification by a second person, and none exists.

**20 of 20 checks in `verify.py` passed; both checks in `verify_failures.py` passed.**

**Repeating the simulation with separate code** (synthetic people created one record at a time, no shared functions, different random numbers)

| Quantity | Study, coverage % | Separate program, coverage % | Repetitions |
|---|---|---|---|
| Sequential trees, untreated, ratio 1 | 82.4 | 83.9 | 1,000 |
| Sequential trees, corrected, ratio 1 | 94.8 | 95.3 | 1,000 |
| Sequential trees, untreated, ratio 100 | 15.8 | 15.4 | 1,000 |
| Sequential trees, corrected, ratio 100 | 94.2 | 94.3 | 1,000 |
| Chow-Liu tree, corrected, primary comparison, ratio 100 | 21.6 | 21.3 | 300 |
| Logistic regression, 5,000 people, hypertension by obesity under 50, corrected | 2.0 | 2.3 | 300 |

The last row used 40 synthetic records per person in the separate program and 100 in the study, to save memory.

**Known answers.** For a generator that resamples real records, theory gives 4.9% untreated coverage at ratio 1,000; we observed 4.3%, 4.8% and 4.6% with 500, 1,000 and 5,000 people. The label was exactly 0. The population truth was recalculated from person records. Mean squared error equalled the sum of its parts.

**Deliberately broken inputs, all detected.** A generator that halves every association: corrected coverage 43.7% and label 1.82. A real sample size overstated four times: 69.8%. A wrong truth: 0.6%.

**First-run failure.** `verify_failures.py` first reported "failed" for both checks, because a full-precision truth was compared with a rounded one at too fine a tolerance. The coverages agreed. The tolerance was corrected and the script rerun.

**Not checked independently:** ratio 1,000 by record-level simulation (only against theory for the control generator, and by rescoring saved estimates); the adversarial forest, combining rules, bootstrap and label under a biased generator; the numeric-data sensitivity analysis; figures, beyond looking at them.
