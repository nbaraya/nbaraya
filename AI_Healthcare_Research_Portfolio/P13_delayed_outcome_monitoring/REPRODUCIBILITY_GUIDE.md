# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
P13_TMP=/scratch/dir sh run_all.sh
```
| Script | Produces |
|---|---|
| 01_models.py | Models, held-out pools (temporary), model summaries |
| 02_simulate.py, simlib.py | Streams and charts (temporary) |
| 02b, 02c, 02d | Post hoc analyses: 75-day window, dose of slowing, learned delay |
| 03_analyse.py | results.json, all_scenarios.csv |
| 04_figures.py, 05_tables.py | Figures and detailed tables |
| 06_manuscript.py | Manuscript, supplement, NUMERICAL_AUDIT.csv |
| 06_Validation/*.py | Checks |

Seeds come from scenario names. `run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted, including the downloads and all simulations. Every result value matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system.
