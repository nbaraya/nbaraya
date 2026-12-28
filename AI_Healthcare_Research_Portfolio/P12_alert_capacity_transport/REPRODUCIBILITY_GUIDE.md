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

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. All result values matched (relative tolerance 1e-6) except one: the test AUROC of the hospital B logistic model on hospital A differed in the sixth decimal (0.693601 and 0.693603). The cause was not established. The manuscript text was identical. It ran on the same computer, by the same AI system. The rerun wrote a new `protocol_lock.json`, because the old one had been deleted; the saved lock file matches `02_Protocol/PROTOCOL_v1.0.md`. `02_models.py` writes the hash only if none exists.
