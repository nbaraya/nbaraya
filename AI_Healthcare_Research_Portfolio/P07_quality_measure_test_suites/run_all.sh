#!/bin/sh
# Reproduce everything: sh run_all.sh  (about 50 min for Synthea on 4 cores, then about 5 min; needs ~7 GB of disk)
set -e; cd "$(dirname "$0")/04_Code"; W="${WORK:-$PWD/../03_Data/work}"; mkdir -p "$W"
[ -f "$W/o3/csv/patients.csv" ] || sh 00_synthea.sh "$W"
python synthea_pool.py "$W/synthea.pkl" "$W/o1/csv" "$W/o2/csv" "$W/o3/csv"
python experiment.py "$W/synthea.pkl" "$W" systematic; python experiment.py "$W/synthea.pkl" "$W" heldout
python analyse.py "$W"; python coverage.py "$W"; python population.py "$W/synthea.pkl"; python figures.py
cd ../06_Validation; python compare_implementations.py > "$W/compare.log"; for q in heldout 0 1 2; do python check_detection.py "$W" $q; done; python summarise_checks.py "$W"; cd ../04_Code
cd ../..; python shared/build_manuscript.py P07_quality_measure_test_suites; python shared/build_package.py P07_quality_measure_test_suites
