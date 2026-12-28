#!/bin/sh
# Reproduce everything: sh run_all.sh  (about 3 min plus the download; 200 MB; a new download will differ from the 2026-12-22 snapshot)
# 05_Results/reviewed_*.csv are inputs (hand-coded reviews of the 2026-12-22 snapshot), not outputs: do not delete them.
set -e; cd "$(dirname "$0")"; W="${WORK:-$PWD/03_Data/work}"; mkdir -p "$W/dev"; R=05_Results
[ -f "$W/manifest.json" ] || python 04_Code/01_download.py "$W"
python 04_Code/02_split.py "$W"; python 04_Code/03_extract.py "$W" development "$W/dev"; python 04_Code/03_extract.py "$W" evaluation "$R"
python 04_Code/04_analyse.py "$W/dev" "$W/dev"; python 04_Code/04_analyse.py "$R" "$R"; python 04_Code/09_flow.py "$W" "$R"; python 04_Code/05_disagreements.py "$W" "$R" "$W/disagreements.txt"
python 04_Code/06_posthoc.py "$W" "$R"; python 04_Code/07_blinded_sample.py "$W" "$R" 06_Validation; python 04_Code/08_figures.py "$R" 07_Figures
python 06_Validation/independent.py "$W" "$R" "$R/independent.json"; python 06_Validation/known_answers.py "$W" "$R" "$R/known.json"
cd ..; python shared/build_manuscript.py P20_registry_effect_reconstruction; python shared/build_package.py P20_registry_effect_reconstruction
