#!/bin/sh
# Reproduce everything: sh run_all.sh  (about 1 to 2 hours; needs the PTB-XL files fetched by P01)
set -e; cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1  # one thread: the logistic model changes slightly with more
export P14_RAW="${P14_RAW:-$PWD/../P01_ecg_algorithm_substitution/03_Data/raw}" P14_TMP="${P14_TMP:-$PWD/03_Data/work}"; mkdir -p "$P14_TMP"
[ -f "$P14_RAW/ptbxl/ptbxl_database.csv" ] || sh ../P01_ecg_algorithm_substitution/04_Code/00_fetch.sh "$P14_RAW"
python 04_Code/01_train.py; python 04_Code/02_analyse.py; python 04_Code/03_figures_tables.py; P14_RETRAIN=1 python 06_Validation/verify.py; python 04_Code/04_build_manuscript.py
