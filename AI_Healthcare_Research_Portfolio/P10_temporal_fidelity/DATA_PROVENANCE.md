# Data provenance
**Source.** National Health and Nutrition Examination Survey (NHANES), public files, National Center for Health Statistics. Files DEMO, GHB, BMX, BPX, TCHOL, DIQ and SMQ. Address, size and SHA-256 of all 49 files are in `05_Results/files.json`. US government public data. No raw data are stored here.

| Cycle | Examined adults >=20 | Complete records | HbA1c missing | Strata / PSUs | Use |
|---|---|---|---|---|---|
| 2005-2006 | 4,773 | 4,202 | 269 | 15 / 30 | Secondary, documented shift |
| 2007-2008 | 5,707 | 5,036 | 351 | 16 / 32 | Secondary, documented shift |
| 2009-2012 | not reported | | | | Development of code only |
| 2013-2014 | 5,588 | 5,101 | 196 | 15 / 30 | Primary |
| 2015-2016 | 5,474 | 4,963 | 273 | 15 / 30 | Secondary |
| 2017-2018 | 5,265 | 4,635 | 247 | 15 / 30 | Primary |

**Laboratory comparability.** Read on CDC pages on 2026-12-28 (GHB documentation for 2011, 2013, 2015, 2017, 2017-March 2020 and 2021-2023; HbA1c advisory of March 2012; laboratory method file 2013). The reasoning is in `PROTOCOL.md`. The 2017-March 2020 page was read through a summarising tool.

**Weights.** WTMEC2YR, the examination weight. Incomplete records were dropped without reweighting.
