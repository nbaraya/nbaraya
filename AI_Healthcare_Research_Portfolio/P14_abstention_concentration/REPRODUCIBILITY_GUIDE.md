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

The steps were run individually; `run_all.sh` as a single command from an empty folder has not been tested.
