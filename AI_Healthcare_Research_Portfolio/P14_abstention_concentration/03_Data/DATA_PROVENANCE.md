# P14 data provenance
- PTB-XL 1.0.3, PhysioNet, doi 10.13026/kfzx-aw45: `ptbxl_database.csv`, `scp_statements.csv`.
- PTB-XL+ 1.0.1, PhysioNet: `12sl_features.csv` (783 columns including `ecg_id`).
- Both as downloaded by the portfolio lead process; licence text ships with each download (`LICENSE.txt`). Raw files are not stored here. Hashes: `raw_sha256.txt`.
- Per-ECG out-of-fold predictions are not stored here; `04_Code/01_train.py` recreates them (about 40 minutes, one core).
