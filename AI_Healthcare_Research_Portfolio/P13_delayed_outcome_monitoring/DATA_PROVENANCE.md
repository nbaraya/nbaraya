# Data provenance
| Dataset | Source | Version | Used |
|---|---|---|---|
| Diabetes 130-US hospitals, 1999-2008 | UCI Machine Learning Repository, dataset 296 | file dated 2023-07 | 101,766 encounters; 69,973 eligible patients, first encounter each |
| PhysioNet/CinC Challenge 2012, sets a and b | https://physionet-open.s3.amazonaws.com/challenge-2012/1.0.0/ | 1.0.0 | 8,000 patients |

Hashes and licence notes (to be confirmed by the author) are in `03_Data/DATA_PROVENANCE.md`. Raw data and patient-level predictions are not stored here.

**Record numbers are not dates.** Every date, delay, missing label and deterioration in this study is simulated. The original analysis used a zip from a shared project download; the clean rerun on 2026-12-28 downloaded both datasets again through `run_all.sh` and gave the same results.
