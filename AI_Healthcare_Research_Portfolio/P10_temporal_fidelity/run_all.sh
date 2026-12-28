#!/bin/sh
# Rebuild everything. Usage: sh run_all.sh [RAWDIR] [PYTHON]. About 2 CPU-hours, of which the two neural generators take about half.
# JOBS sets how many known-trend cells run at once (default 1). Each cell has its own seed, so the number does not change results.
set -e; cd "$(dirname "$0")"; RAW=${1:-$PWD/03_Data/raw}; PY=${2:-python}; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; mkdir -p "$RAW" 05_Results 07_Figures 08_Tables
$PY 04_Code/00_download.py "$RAW"
$PY 04_Code/run.py "$RAW" flow truth real:primary real:early real:late real:assay boot
echo cart_res_sep cart_res_cond cart_fit_sep cart_fit_cond cart_ign_sep cart_ign_cond cart_col_sep cart_col_cond copula_res_sep copula_res_cond arf_res_sep arf_res_cond cartout_res_cond leaf20_res_cond leaf50_res_cond leaf20_res_sep leaf50_res_sep early_res_cond early_res_sep | tr ' ' '\n' | xargs -P "${JOBS:-1}" -I{} "$PY" 04_Code/run.py "$RAW" known:{}
$PY 04_Code/run.py "$RAW" diag posthoc carried
for s in sep cond; do $PY 04_Code/run.py "$RAW" deep:TVAE:$s:12 deep:CTGAN:$s:8; done
$PY 04_Code/summarise.py; $PY 04_Code/figures.py; $PY 06_Validation/verify.py "$RAW"
cd ..; $PY shared/build_manuscript.py P10_temporal_fidelity; $PY shared/build_package.py P10_temporal_fidelity
