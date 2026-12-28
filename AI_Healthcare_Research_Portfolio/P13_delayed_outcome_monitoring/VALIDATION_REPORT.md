# P13 validation report (2026-12-28)
All checks were written and run by the same AI system that wrote the analysis. This is not a check by a second person.

| Check | Route | Result |
|---|---|---|
| Charts | Patient-by-patient loops written from the protocol, three label processes, same patients | Largest difference below 0.000001 |
| Delay distributions, window lengths | Direct summation | Match (43, 36, 75 days) |
| Simulator | Event rates, mean delays, share never recorded | Match expected values |
| Known answers | No delay makes all strategies equal the oracle; all events, no events; likelihood ratio averages 1 | Pass |
| Broken input | Labels leaked early; inverted predictions | Both change the result |
| Results | Limits, detection times and false-alarm rates recalculated from saved streams | Match |
| Total for `verify.py` | | 37 of 37 pass |
| Learned-delay charts | Separate slow program, same patients | Largest difference below 0.00001 |
| Delay estimator | Recovers the true distribution within 0.004 where the uncorrected version errs by 0.10; unaffected by erasing future labels | Pass |
| Learned-delay table | 18 cells recalculated | Match |
| Every audited number | Reloaded and compared with the text (`audit_check.json`) | Match |

**Complete second simulation.** A separate generator and the slow charts were run on new streams (10 patients a day), using the limits already set.

| Run | Primary contrast in that setting, days (SE) | Main program | z |
|---|---|---|---|
| Seed 2024, 300 streams | 22.2 (1.1) | 19.4 | 2.5 |
| Seed 7, 1,200 streams | 18.9 (0.6) | 19.4 | −0.8 |

The first run passed the 3-SE rule but was close enough to need a second, larger run, which agreed. We read the first as chance. Both are reported.

**Not independently checked.** The trained models; the full simulation at 30 patients a day or under operational changes (only charts and summaries were recalculated there); the 75-day and dose analyses beyond shared code; whether the delay assumptions are realistic.
