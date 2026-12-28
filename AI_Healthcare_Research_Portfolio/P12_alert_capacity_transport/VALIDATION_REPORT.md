# Validation report
**Who checked.** The same AI system that did the study, with separately written programs. This is not verification by a second person, nor by a separate agent.

| Check | Result |
|---|---|
| Alert rules, onset rule and scoring on hand-made cases | All 8 pass |
| Workload, raw and adjusted detection of all 8 transferred policies, recomputed from raw label files with plain loops | Largest difference below 0.000001 |
| Future data in features: 200 records per hospital cut at a random hour | 0 and 0 differ |
| Same test with records deliberately reversed | 200 and 200 of 200 differ, as they should |
| Null: onsets shuffled between patients | Timely detection falls from 43% to 3% (A to B) and from 37% to 3% (B to A) |
| Broken: label start used as onset | Changes to 38% and 33% |
| Second queue simulator, 25 replicates, 28 settings | Identical where order has no ties; elsewhere means differ by at most about 0.3 per 100 slots, from random tie-breaking |
| Queue, broken: only the onset hour counts | 3.8 falls to 0.9 |

**A bug found this way.** The feature code failed on single records shorter than the look-back. Corrected; it could not affect the full-data run.

**Shared pieces.** The checks used the study's scores, thresholds, patient split and (for the queue) arrival draws.

**Not checked independently:** model fitting, choice of thresholds, bootstrap intervals, local-sample experiment, double and half capacity, the 12 h pause, figures.
