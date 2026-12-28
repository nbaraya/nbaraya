# Data provenance
| | |
|---|---|
| Source | PhysioNet/Computing in Cardiology Challenge 2019, version 1.0.0, training sets A and B |
| Obtained from | https://physionet-open.s3.amazonaws.com/challenge-2019/1.0.0/ (official AWS mirror), 2026-12-28 |
| Licence | The LICENSE.txt in the release is the Open Database License (ODbL) with a second licence for contents to be confirmed. **Author: read the file and the project page before redistributing anything derived** |
| Cite | 10.1097/CCM.0000000000004145 and 10.1161/01.CIR.101.23.e215 |
| Files | A: 20,336; B: 20,000 |
| Integrity | The release publishes SHA-256 values only for the licence and two diagrams. Each record was checked against the MD5 (ETag) reported by the mirror: 20,336 and 20,000 matched. This shows complete transfer, not agreement with PhysioNet's own site. Fingerprints of the file lists are in `05_Results/download.json` |
| Privacy | De-identified, public. No raw data are stored in this folder |

**Rules applied.** Onset = first positive label hour + 6. Label positive in the first recorded hour (203 in A, 223 in B): onset unknown, kept in training and workload, left out of the timeliness denominator. Records of patients with sepsis end at most 3 hours after onset. No record was excluded.
