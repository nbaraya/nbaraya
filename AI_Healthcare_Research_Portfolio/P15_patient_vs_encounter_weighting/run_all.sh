#!/bin/sh
# Reproduce everything: sh run_all.sh  (roughly one to two hours on one core of a shared machine; about 3 GB of memory)
set -e; cd "$(dirname "$0")/04_Code"; W="${WORK:-$PWD/../03_Data/work}"; mkdir -p "$W"; export OMP_NUM_THREADS=1
python 00_download.py "$W"; python 01_score.py "$W"; python 02_evaluate.py "$W" 1000; python 03_simulation.py 100
python 04_posthoc.py "$W" 60; python 04b_extra.py "$W"; python 05_figures.py
python ../06_Validation/independent_check.py "$W"
sh ../01_Literature/build.sh
cd ../..; python shared/build_manuscript.py P15_patient_vs_encounter_weighting; python shared/build_package.py P15_patient_vs_encounter_weighting
