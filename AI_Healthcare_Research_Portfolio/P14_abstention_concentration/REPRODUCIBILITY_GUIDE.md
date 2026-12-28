# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Training takes about 40 minutes on one core. Set `P14_RAW` to reuse downloaded data and `P14_TMP` for temporary files.

| Script | Produces |
|---|---|
| 01_train.py | Out-of-fold predictions |
| 02_analyse.py | results.json, estimates.csv, by_recording_count.csv |
| 03_figures_tables.py | Figures 1 to 3 and tables |
| 06_Validation/verify.py | verification.json, verification_log.txt |
| 04_build_manuscript.py | Manuscript and NUMERICAL_AUDIT.csv |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. A first attempt with several processor threads changed the logistic regression sensitivity analysis slightly (for example, excess 4.3 instead of 4.2 points); the command now fixes one thread.
