# P14 validation report (2026-12-28)
`verify.py` was written separately and shares no code with `04_Code`, but by the same AI system. It is not a second human check. It reads the same raw files and the same saved out-of-fold predictions. Full output: `verification_log.txt`, `verification.json`.

**Result: 33/33 checks pass.**

| Area | Route used | Agreement |
|---|---|---|
| Primary observed share | dictionaries, sorting | exact |
| Expected under random referral | 1,000 simulated allocations v analytic formula | 3.15% v 3.15% |
| Primary CI | 400 explicit patient resamples | within 0.11 percentage points at each limit |
| Case mix S1-S4 | 200 permutations within strata v leave-patient-out rates | within 0.13 percentage points |
| Case mix S5 | rebuilt features, different solver | 3.57% v 3.57% |
| Ensemble, conformal scores | recomputed | match |
| Error by referral group, all-wrong share, first-two-ECG pairs, >365-day gap | recomputed | exact |
| Policies A, B, C | own Newton solver, patient-by-patient loop | match |
| Fold 10 retrained, native LightGBM API, new seed | probability correlation 0.995; error 12.3% v 12.2% | pass |
| Known answers | enumeration; random score gives no excess; constant score per patient gives about 20% | pass |
| Broken input | shuffled patient IDs remove excess; reversed score changes result | pass |
| Leakage | no patient in two folds | pass |

**Investigated anomaly.** Policies A and B gave identical net counts (155 patients, 149 errors). This is a coincidence, not a bug: B changed 545 predictions and 64 referrals, and 45 patients changed always-referred status, with changes cancelling. The second program gave the same result.

**Not independently checked:** policy B0, multi-label set size, logistic model, workload figures, subgroups other than the >365-day gap, and out-of-fold predictions for folds 1-9. Tolerances for S3 and S4 were wide (1.2 and 1.5 points) because the two methods differ by design; actual differences were small.

**Development note.** Before real predictions existed, both programs were run on random-number predictions to find bugs. The primary excess was then -0.3 points (10 resamples), as expected under no effect.
