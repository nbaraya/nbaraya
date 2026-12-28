# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Needs Java 17 or later, pandoc, about 7 GB of disk and an internet connection. Synthea took about 50 minutes on a busy four-core machine; everything else takes a few minutes. Set `WORK` to choose the working folder.

| Script | Produces |
|---|---|
| 00_synthea.sh, synthea_pool.py | Synthetic population |
| experiment.py | Output of every faulty program on every patient |
| analyse.py | results.json and tables |
| population.py | population.json |
| figures.py | Figures 1 to 3 |

Checks: `06_Validation/known_answers.py`, `compare_implementations.py`, `check_detection.py`. The steps were run individually; `run_all.sh` as a single command from an empty folder has not been tested. Synthea may not be perfectly repeatable across Java versions.
