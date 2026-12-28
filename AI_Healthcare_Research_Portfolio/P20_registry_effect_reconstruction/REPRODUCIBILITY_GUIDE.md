# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Set `WORK` to choose the working folder. If it already holds the snapshot, the download is skipped.

| Script | Produces |
|---|---|
| 01_download.py, 02_split.py | Snapshot, manifest, development and evaluation files |
| rules.py, 03_extract.py (frozen) | trials.csv, analyses.csv |
| 04_analyse.py (frozen) | results.json, comparison.csv, failures.csv, subgroups.csv |
| 05_disagreements.py | Records of 30 disagreements for reading |
| 06_posthoc.py | posthoc.json |
| 07_blinded_sample.py | Blank form and key (never overwrites an existing form) |
| 08_figures.py | Figures 1 to 3 |
| ../06_Validation/independent.py, known_answers.py | independent.json, known.json |

The `reviewed_*.csv` files record readings by the AI system and are not produced by code. `run_all.sh` was run from the saved snapshot in a separate copy of this folder in about 2.5 minutes, and every file in `05_Results` and `06_Validation` was identical. The download step was not repeated.
