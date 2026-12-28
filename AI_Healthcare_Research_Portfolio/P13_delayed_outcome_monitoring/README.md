# P13: delayed-outcome monitoring
Run in order (TMP = scratch folder laid out as in `03_Data/DATA_PROVENANCE.md`; single core, about 2 h):
```
for s in 0 1 2 3 4 5; do python 04_Code/01_models.py TMP $s; done
for p in A D B C E; do python 04_Code/02_simulate.py TMP $p; done
python 04_Code/02b_posthoc_long_window.py TMP     # post hoc
python 04_Code/02c_posthoc_dose.py TMP            # post hoc
python 04_Code/03_analyse.py TMP
python 04_Code/04_figures.py TMP
python 04_Code/05_tables.py
python 06_Validation/verify.py TMP
```
numpy, pandas, scipy, scikit-learn, lightgbm, matplotlib. Seeds are derived from scenario names. Status: AWAITING AUTHOR REVIEW.
