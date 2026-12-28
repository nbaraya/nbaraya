# Validation report
**Who checked.** The same AI system that did the study wrote the second program. This is not verification by a second person, and none exists.

**Second program**, written from the protocol without importing the study code, from the raw files

| | Study | Second program |
|---|---|---|
| Participants | 161 | 161 |
| Outages | 40,708 | 40,708 |
| Error with complete data | 7.3354 | 7.3354 |
| Interpolation | 0.2068 | 0.2068 |
| Forward fill | 0.8613 | 0.8613 |
| Waiting | 1.2389 | 1.2389 |
| Interpolation minus waiting | −1.0321 (−1.16 to −0.91) | −1.0321 (−1.15 to −0.91) |

**Shared pieces.** The same boosting library with the same settings. The author of both programs is the same AI system, which knew the first result.

**Constructed tests:** 38 of 38 pass. They cover constant glucose, straight-line glucose, changes to hidden readings, changes to later readings, and a strategy built to cheat. On the first run three failed because the expected answers were wrong; those expectations were corrected and the study code was not touched.

**Order of protocol and results.** The lock file gives 2026-12-28T02:41:52Z, before the test run began. This is the project's own record. The protocol was not in git before the results existed, so version control does not show that it came first.

**Not checked independently:** Gaussian process, indicators, retraining, submodels, ridge, other horizons and durations, rapid change, real gaps, figures.
