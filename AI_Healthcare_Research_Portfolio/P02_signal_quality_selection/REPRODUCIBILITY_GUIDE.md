# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock -r requirements.txt
WORK=/folder/with/5GB sh run_all.sh
```
Needs pandoc and an internet connection. The download is 2.9 GB. Analysis takes about 5 to 10 minutes on a busy four-core machine; the rest a few minutes.

| Script | Produces |
|---|---|
| 00_fetch.sh, 01_extract.py | Data, reduced to what is used |
| 02_windows.py (uses common.py) | One table of windows per dataset |
| 03_analyse.py | results.json, participants.csv, curves.csv, activity.csv |
| 04_posthoc.py | posthoc.json |
| 05_figures.py | Figures 1 to 3 |

Checks: `06_Validation/known_answers.py`, `independent_check.py`. Seeds are fixed. The steps were run individually; `run_all.sh` as a single command from an empty folder has not been tested.
