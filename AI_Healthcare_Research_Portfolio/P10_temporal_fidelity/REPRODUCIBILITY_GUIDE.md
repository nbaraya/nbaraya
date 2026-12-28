# Reproducibility guide
```
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt        # torch: use the CPU build
JOBS=4 sh run_all.sh
```
Needs pandoc for the documents, internet access for the first step, about 1 GB of memory and roughly 2 to 3 CPU-hours.

| Part of `run.py` | Produces |
|---|---|
| flow, truth | `flow.json`, `truth.json` |
| real:primary, early, late, assay | `real_*.csv.gz` (one row per synthetic file) |
| boot | `boot.csv.gz` |
| known:CELL | `known_CELL.csv.gz` |
| diag | `diag.csv.gz` |
| posthoc, carried | `posthoc.csv.gz`, `carried.csv.gz` |
| deep:KIND:DESIGN:N | `deep_*.csv.gz` |

`summarise.py` turns these into `real.csv`, `known.csv`, `diagnostics.csv` and `summary.json`; `figures.py` draws the figures.

**Limits.** `JOBS=4 sh run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted, including the download. Every result value matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. The original analysis was run in parts. After the copula was corrected, its rows in `real_primary.csv.gz` were replaced by a rerun with the same seeds; an unaffected cell was confirmed to reproduce. Neural generators may differ slightly on other hardware.
