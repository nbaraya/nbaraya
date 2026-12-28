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

Checks: `06_Validation/known_answers.py`, `compare_implementations.py`, `check_detection.py`. `run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted. Every value in the regenerated result files matched (relative tolerance 1e-6), and the manuscript text was identical. It ran on the same computer, by the same AI system. The Synthea records were reused, not generated again. The validation steps were added to the command before this test. Synthea may not be perfectly repeatable across Java versions.
