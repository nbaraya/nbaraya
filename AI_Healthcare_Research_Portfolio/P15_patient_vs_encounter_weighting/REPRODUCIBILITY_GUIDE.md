# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs pandoc, internet access and about 3 GB of memory. Set `WORK` to choose the working folder.

| Script | Produces |
|---|---|
| 00_download.py | Raw data, hash check |
| 01_score.py | Out-of-fold scores; `cohort.json`, `random_intercept.json` |
| 02_evaluate.py | `yield.csv`, `primary.json`, `models.csv`, `reference.json` |
| 03_simulation.py | `simulation.json` |
| 04_posthoc.py, 04b_extra.py | `posthoc.json`, `extra.json` |
| 05_figures.py | Figures 1 to 3 |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. Finished parts are skipped on a rerun; delete the working folder to start afresh.
