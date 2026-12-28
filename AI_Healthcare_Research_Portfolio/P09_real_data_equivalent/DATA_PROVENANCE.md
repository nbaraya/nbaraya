# Data provenance
| Dataset | Source | Version | Licence | Check |
|---|---|---|---|---|
| Diabetes 130-US hospitals, 1999 to 2008 | UCI Machine Learning Repository, dataset 296 | File dated 2023-07 | CC BY 4.0 [AUTHOR TO CONFIRM on the page] | MD5 in `04_Code/00_download.py` |
| PhysioNet/CinC Challenge 2012, sets a, b, c and outcomes | physionet-open.s3.amazonaws.com/challenge-2012/1.0.0 | 1.0.0 | Open access [AUTHOR TO CONFIRM licence text] | MD5 in `04_Code/00_download.py` |

Diabetes: 101,766 encounters, 71,518 patients, 1,545 deaths or hospice discharges removed, 69,973 analysed. ICU: 12,000 patients, none removed.

No patient records or synthetic records are stored in this folder. `05_Results/per_draw.csv.gz` holds performance per model.
