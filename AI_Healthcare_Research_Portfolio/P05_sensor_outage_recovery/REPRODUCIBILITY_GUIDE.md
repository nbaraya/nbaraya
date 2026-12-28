# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
`RAW` and `WORK` choose the folders for downloads and intermediate files. Finished parts are saved and skipped on a second run. One thread, about 15 minutes.

| Script | Produces |
|---|---|
| 01_download.py | Raw files and manifest |
| 02_prepare.py (frozen) | Segments, split, data_summary.json |
| outage.py, 03_run.py (frozen) | Models and errors by participant |
| 04_analyse.py (frozen) | results.json, summary.csv |
| 05_natural.py (frozen) | natural.json |
| 06_posthoc.py, 08_extras.py | posthoc.json and small derived numbers |
| 07_figures.py | Figures 1 to 3 |
| ../06_Validation/independent.py, known_answers.py | independent.json, known.json |

`run_all.sh` was run in a separate copy of this folder from the downloaded raw files, with models refitted from the start. Every computed result file in `05_Results` was identical. The download was not repeated, and the lock file is a record, not an output of the script. The development run on training participants is not part of `run_all.sh`.
