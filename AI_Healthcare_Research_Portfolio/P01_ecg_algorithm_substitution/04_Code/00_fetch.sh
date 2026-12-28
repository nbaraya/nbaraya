#!/bin/sh
# Download the open PTB-XL and PTB-XL+ files used here from PhysioNet's AWS mirror and check hashes. Usage: 00_fetch.sh DIR
set -e; H="$(cd "$(dirname "$0")" && pwd)"; M=https://physionet-open.s3.amazonaws.com; mkdir -p "$1/ptbxl" "$1/ptbxlplus"
for f in ptbxl_database.csv scp_statements.csv; do curl -sSf -o "$1/ptbxl/$f" "$M/ptb-xl/1.0.3/$f"; done
for f in 12sl_features.csv ecgdeli_features.csv unig_features.csv feature_description.csv; do curl -sSf -o "$1/ptbxlplus/$f" "$M/ptb-xl-plus/1.0.1/features/$f"; done
(cd "$1" && sha256sum -c "$H/data.sha256")
