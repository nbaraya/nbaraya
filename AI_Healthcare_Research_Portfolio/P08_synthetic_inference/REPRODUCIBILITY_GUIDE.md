# Reproducibility guide
```
python3.11 -m venv venv && . venv/bin/activate
pip install -r ../shared/requirements.lock
sh run_all.sh
```
Set `WORK` to choose the working folder. Conditions already saved there are skipped. The simulations take about 98 minutes on one core, and the rest about ten.

| Script in `04_Code` | Produces |
|---|---|
| population.py | Downloads NHANES; population file and `03_Data/population_summary.json` |
| generators.py, contrasts.py | Generators; definitions of all comparisons |
| simulate.py, numeric_sensitivity.py | One file per condition |
| analyse.py | results.json, coverage and diagnostic tables |
| posthoc.py | posthoc.json |
| derived.py | derived.json: regrouped values for the text |
| figures.py | Figures 1 to 3 and `08_Tables/full_*.csv` |
| ../06_Validation/verify.py, verify_failures.py | verification.json, verify_failures.json |

`run_all.sh` was run in a separate copy of this folder from the saved simulation files; every file in `05_Results` and `08_Tables` was identical. The simulation step was repeated for two of the 16 conditions (logistic regression and Chow-Liu tree, 5,000 people) and gave identical estimates. The other conditions and the download were not repeated.
