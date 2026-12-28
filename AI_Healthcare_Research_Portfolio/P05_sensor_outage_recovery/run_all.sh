#!/bin/sh
# Reproduce everything: sh run_all.sh  (one thread, about 15 min plus a small download). Development runs on training data: python 04_Code/03_run.py WORK dev
set -e; cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; PY="${PYTHON:-python}"; RAW="${RAW:-$PWD/03_Data/raw}"; W="${WORK:-$PWD/03_Data/work}"; R=05_Results; mkdir -p "$W"
$PY 04_Code/01_download.py "$RAW" 03_Data/snapshot_manifest.json; $PY 04_Code/02_prepare.py "$RAW" "$W" "$R"
$PY 04_Code/03_run.py "$W" test; $PY 04_Code/04_analyse.py "$W/test" "$R"; $PY 04_Code/05_natural.py "$W" test "$R"; $PY 04_Code/06_posthoc.py "$W/test" "$R"; $PY 04_Code/08_extras.py "$W" "$R"
$PY 06_Validation/independent.py "$RAW" "$R/independent.json"; $PY 06_Validation/known_answers.py 04_Code "$W/test" "$R/known.json"; $PY 04_Code/07_figures.py "$R" 07_Figures
[ -n "$NOBUILD" ] || { cd ..; $PY shared/build_manuscript.py P05_sensor_outage_recovery; $PY shared/build_package.py P05_sensor_outage_recovery; }
