# Data provenance
| | |
|---|---|
| Source | Diabetes 130-US hospitals for years 1999-2008, UCI Machine Learning Repository, dataset 296 |
| Obtained from | https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip. The archive was already on the machine when this study began; `00_download.py` checks a fresh copy against the hash below |
| SHA-256 of archive | f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a |
| Licence | CC BY 4.0 |
| Cite | 10.1155/2014/781670 |
| Size | 101,766 encounters, 71,518 patients |
| Privacy | De-identified, public. No raw data are stored in this folder |

**Rules applied.** Excluded: discharge codes 11, 13, 14, 19, 20, 21 (death, hospice), 2,423 encounters. Development sample: 10,498 patients, removed. "None" in the laboratory columns means "not measured" and was kept as a category. Weight and payer code were not used.

**Encounter order.** No dates exist. Order by identifier fits age, prior-year counts and readmission labels, but 18 age reversals and 13 deaths that are not last show it is not perfect.
