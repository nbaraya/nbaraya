#!/bin/sh
# Reproduce everything: P13_TMP=/scratch/dir sh run_all.sh   (about 3 h on one core, 3 GB disk, 4 GB memory). Raw data layout: DATA_PROVENANCE.md
set -e; cd "$(dirname "$0")"; W="${P13_TMP:-$PWD/03_Data/work}"; export OMP_NUM_THREADS=1; mkdir -p "$W/uci_x" "$W/ici/a" "$W/ici/b"
B=https://physionet-open.s3.amazonaws.com/challenge-2012/1.0.0
[ -f "$W/uci_x/diabetic_data.csv" ] || { curl -fL -o "$W/uci.zip" https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip; unzip -o -q "$W/uci.zip" -d "$W/uci_x"; }
for s in a b; do [ -f "$W/ici/Outcomes-$s.txt" ] || { curl -fL -o "$W/ici/set-$s.tar.gz" $B/set-$s.tar.gz; curl -fL -o "$W/ici/Outcomes-$s.txt" $B/Outcomes-$s.txt; tar xzf "$W/ici/set-$s.tar.gz" -C "$W/ici/$s"; }; done
for s in 0 1 2 3 4 5; do python 04_Code/01_models.py "$W" $s; done
for p in A D B C E; do python 04_Code/02_simulate.py "$W" $p; done
python 04_Code/02b_posthoc_long_window.py "$W"; python 04_Code/02c_posthoc_dose.py "$W"
for p in A B; do python 04_Code/02d_posthoc_learned_delay.py "$W" run $p; done; python 04_Code/02d_posthoc_learned_delay.py "$W" analyse
python 04_Code/03_analyse.py "$W"; python 04_Code/04_figures.py "$W"; python 04_Code/05_tables.py; python 04_Code/06_manuscript.py
(cd .. && python shared/build_package.py P13_delayed_outcome_monitoring)
python 06_Validation/verify.py "$W"; python 06_Validation/verify_learned.py "$W"
python 06_Validation/verify_end_to_end.py "$W" 2024 300; python 06_Validation/verify_end_to_end.py "$W" 7 1200; python 06_Validation/check_audit.py "$W"
