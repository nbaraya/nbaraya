# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs about 400 MB of disk, internet for the first run, pandoc for the DOCX, and roughly 20 to 40 minutes on four idle cores. Set `PTB_DIR` to reuse downloaded data and `WORK` for temporary files.

| Script | Produces |
|---|---|
| 01_main.py | Fitted models' predictions |
| 02_evaluate.py | results.json, variants.csv, three_algorithms.csv, agreement.csv |
| 04_supplementary.py | supplementary.json |
| 05_, 06_rotation | rotation.csv, rotation_summary.json |
| 07_harmonised.py | harmonised.json |
| 03_figures.py | Figures 1 to 3 |

Independent check: `python 06_Validation/independent_check.py`. Multithreaded tree fitting may change the last digits. The steps were run individually; `run_all.sh` as a single command from an empty folder has not been tested.
