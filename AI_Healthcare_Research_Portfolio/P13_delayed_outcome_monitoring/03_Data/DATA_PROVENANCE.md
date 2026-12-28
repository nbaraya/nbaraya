# Data provenance
| Dataset | Source | Retrieved | Version | Licence | md5 |
|---|---|---|---|---|---|
| Diabetes 130-US hospitals 1999-2008 | UCI Machine Learning Repository, dataset 296 (zip supplied to this project by the portfolio's shared download) | 2026-12-28 | file dated 2023-07 | CC BY 4.0 per UCI [AUTHOR TO CONFIRM on the dataset page] | see below |
| PhysioNet/CinC Challenge 2012 sets a, b and outcomes | https://physionet-open.s3.amazonaws.com/challenge-2012/1.0.0/ (official open mirror) | 2026-12-28 | 1.0.0 | Open access; licence text on the PhysioNet page [AUTHOR TO CONFIRM] | set-a.tar.gz 9b2e6ff6634c117b9fa9582c74570212; set-b.tar.gz 3b8e3a0919b6214ab386edaa4a6ed629; Outcomes-a.txt 69f10987a4684e86c5b6aa122f3b9df2; Outcomes-b.txt 0f71fa7975c855d542da6d7333827a51 (all equal the server ETags) |

No raw or patient-level data are stored in this folder. Record identifiers and archive order are not chronological; every date, delay, missing label and deterioration in this study is simulated.
Layout expected by the scripts: `TMP/uci_x/diabetic_data.csv`, `TMP/ici/a/**.txt`, `TMP/ici/b/**.txt`, `TMP/ici/Outcomes-{a,b}.txt`.
UCI diabetic_data.csv md5: 502f0cc004e4cf71536ec2e61596e42f
