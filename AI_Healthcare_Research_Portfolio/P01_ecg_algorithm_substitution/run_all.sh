#!/bin/sh
# Reproduce everything: sh run_all.sh   (about 20 min on 4 idle cores; needs ~400 MB)
set -e; cd "$(dirname "$0")/04_Code"; export PTB_DIR="${PTB_DIR:-$PWD/../03_Data/raw}" OMP_NUM_THREADS=1; W="${WORK:-$PWD/../03_Data/work}"; mkdir -p "$W"
[ -f "$PTB_DIR/ptbxl/ptbxl_database.csv" ] || sh 00_fetch.sh "$PTB_DIR"
python 01_main.py "$W"; python 02_evaluate.py "$W"; python 04_supplementary.py "$W"; python 05_rotation.py 3; python 06_rotation_summary.py; python 07_harmonised.py 4; python 03_figures.py
cd ../..; python shared/build_manuscript.py P01_ecg_algorithm_substitution
