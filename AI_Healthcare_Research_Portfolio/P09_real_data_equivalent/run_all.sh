#!/bin/sh
# Reproduce everything: sh run_all.sh   (about 2.5 CPU-hours on one core; finished draws are skipped if it is restarted)
set -e; cd "$(dirname "$0")"; W="${WORK:-$PWD/03_Data/work}"; mkdir -p "$W/raw" "$W/runs" "$W/ph"; R=05_Results; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python 04_Code/00_download.py "$W/raw"; r="$W/raw"; python 04_Code/01_prepare.py $r/diabetic_data.csv $r/set-a.tar.gz $r/set-b.tar.gz $r/set-c.tar.gz $r "$W" "$R"
for d in icu diabetes; do python 04_Code/02_run.py $d 0 40 "$W" "$W/runs"; python 04_Code/05_posthoc.py run $d 100 140 "$W" "$W/ph"; done
python 04_Code/03_analyse.py "$W" "$W/runs" "$R"; python 04_Code/05_posthoc.py analyse "$W" "$W/runs" "$W/ph" "$R"
python 06_Validation/independent.py "$W" "$W/runs" "$R"; python 06_Validation/known_answers.py x "$R"; python 04_Code/06_summary.py "$W/runs" "$R"; python 04_Code/04_figures.py "$R" 07_Figures
cd ..; python shared/build_manuscript.py P09_real_data_equivalent; python shared/build_package.py P09_real_data_equivalent
