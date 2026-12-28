#!/bin/sh
# Full reproduction. PYTHON and WORK (temporary folder, about 1 GB) may be set. Single core, about 2.5 hours.
set -e; cd "$(dirname "$0")"; ROOT=$PWD; PYTHON=${PYTHON:-python3}; WORK=${WORK:-$ROOT/work}; mkdir -p "$WORK/runs"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
$PYTHON 04_Code/population.py "$WORK/nhanes" "$WORK/pop.npz" 03_Data/population_summary.json
bash 04_Code/run_all.sh "$PYTHON" "$WORK/pop.npz" "$WORK/runs"      # skips conditions already saved in WORK/runs
$PYTHON 04_Code/analyse.py "$WORK/runs" 05_Results
$PYTHON 04_Code/posthoc.py "$WORK/runs" 05_Results
$PYTHON 04_Code/derived.py 05_Results
$PYTHON 04_Code/figures.py 05_Results 07_Figures 08_Tables
$PYTHON 06_Validation/verify.py "$WORK/nhanes" "$WORK/runs" 05_Results/results.json 05_Results/verification.json 1000
$PYTHON 06_Validation/verify_failures.py "$WORK/nhanes" "$WORK/runs" 05_Results 05_Results/verify_failures.json 300
