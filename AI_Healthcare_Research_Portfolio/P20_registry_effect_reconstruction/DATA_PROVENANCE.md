# Data provenance
| | |
|---|---|
| Source | ClinicalTrials.gov API v2, https://clinicaltrials.gov/api/v2/studies |
| Version | API 2.0.5; data timestamp 2026-12-22T10:00:05 |
| Retrieved | 2026-12-28, no key, generic client name |
| Filter | Interventional, completed, has results, randomized, parallel assignment |
| Records | 34,535; 24,090 with exactly two arms |
| Split | SHA-256 of "P20" + trial number, mod 100, below 15 = development (3,644); rest = evaluation (20,446) |
| Hashes | `03_Data/snapshot_manifest.json`, one SHA-256 per page |
| Privacy | Aggregate public results; no participant data |

The raw pages (118 MB compressed) are not in this folder, and the registry changes daily, so they cannot be downloaded again unchanged. The evaluation set taken from them (20,446 trials with exactly two arms) is kept as `03_Data/evaluation_snapshot_2026-12-22.jsonl.xz` (37 MB, in the repository but not in the ZIP; SHA-256 `c5e2bd20b00189fc2ecaa04b2f0be2e7ad334a3a2ee78d8c271a0316fa02e9c9`). To rerun the evaluation: unpack it, save it as `evaluation.jsonl.gz` in the work folder, and start at the evaluation step of `run_all.sh`. The development set (3,644 trials) and the independent program's page-level input are not kept.
