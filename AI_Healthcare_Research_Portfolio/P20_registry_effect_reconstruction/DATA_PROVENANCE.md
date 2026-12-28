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

The raw pages (118 MB compressed) are not in this folder. The registry changes daily, so a new download will not give identical numbers. **Keep a copy of the snapshot if exact reproduction matters; it currently exists only in temporary storage.**
