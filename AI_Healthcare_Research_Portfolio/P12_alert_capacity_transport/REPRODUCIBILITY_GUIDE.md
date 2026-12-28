# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs pandoc, internet access and about 3 GB of memory. Set `WORK` to choose the working folder. The times in `run_all.sh` are estimates from a shared machine.

| Script | Produces |
|---|---|
| 00_download.py, 01_prepare.py | Records, split, features; `download.json`, `cohort.json` |
| 02_models.py | Scores; `models*.json`; locks the protocol hash |
| 03_policies.py | `transfer.json`, `factorial.csv`, `local_n.csv`, `budgets.csv`, `sensitivity.csv`, `seeds.csv` |
| 04_queue.py, 05_queue_summary.py | `queue.csv` |
| 06, 07, 08 | Post hoc results |
| 09_figures.py | Figures 1 to 3 |

The steps were run one by one; `run_all.sh` as a single command from an empty folder has not been tested. `02_models.py` writes the hash only if none exists.
