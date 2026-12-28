#!/bin/sh
# Reproduce everything: sh run_all.sh  (about 2 to 3 h on two cores; downloads 255 MB; needs about 3 GB of memory)
set -e; cd "$(dirname "$0")/04_Code";  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; W="${WORK:-$PWD/../03_Data/work}"; mkdir -p "$W/raw"
python 00_download.py "$W"; python 01_prepare.py "$W"
for k in 0 1 2 3 4 5; do python 02_models.py "$W" $k; done
python 03_policies.py "$W"; python 04_queue.py "$W" AB; python 04_queue.py "$W" BA; python 05_queue_summary.py "$W"
python 06_posthoc.py "$W"; python 07_noclock.py "$W"; python 08_queue_lockout.py "$W"; python 09_figures.py
cd ../06_Validation; python leakage_check.py "$W"; python independent_check.py "$W"; python queue_check.py "$W"
cd ../..; python shared/build_manuscript.py P12_alert_capacity_transport; python shared/build_package.py P12_alert_capacity_transport
