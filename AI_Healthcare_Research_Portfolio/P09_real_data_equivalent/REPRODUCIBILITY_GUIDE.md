# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Set `WORK` to choose the working folder. Finished draws are skipped, so the run can be restarted.

| Script | Produces |
|---|---|
| 00_download.py, 01_prepare.py | Raw files, analysis tables, flow.json |
| gen.py, equiv.py | Generators and learners; the measure |
| 02_run.py | One file of test-set predictions per draw (main run: 103 process-minutes on a shared machine) |
| 03_analyse.py | results.json, equivalence.csv, curves.csv, performance.csv, per_draw.csv.gz |
| 05_posthoc.py | posthoc.json |
| 06_summary.py | summary.json |
| 04_figures.py | Figures 1 to 3 |
| ../06_Validation/independent.py, known_answers.py | independent.json, known.json |

`run_all.sh` was run as a single command on 2026-12-28 from a fresh copy with a newly installed environment and the saved results deleted, including all model fits. Every result value matched (relative tolerance 1e-6) apart from recorded run times, and the manuscript text was identical. It ran on the same computer, by the same AI system. Predictions per draw are in temporary storage only and must be regenerated. `equiv.py`, `gen.py` and scripts 01 to 03 match the hashes in the protocol.
