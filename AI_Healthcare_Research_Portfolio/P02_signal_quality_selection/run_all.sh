#!/bin/sh
# Rebuild everything. WORK must have about 5 GB free.
set -e
cd "$(dirname "$0")"; export WORK="${WORK:-/tmp/p02_work}" OPENBLAS_NUM_THREADS=1
sh 04_Code/00_fetch.sh
python 04_Code/01_extract.py "$WORK"
python 04_Code/02_windows.py "$WORK"
python 04_Code/03_analyse.py "$WORK"
python 04_Code/04_posthoc.py "$WORK"
python 04_Code/05_figures.py
python 06_Validation/known_answers.py "$WORK"
python 06_Validation/independent_check.py "$WORK"
python ../shared/build_manuscript.py .
python ../shared/build_package.py .
