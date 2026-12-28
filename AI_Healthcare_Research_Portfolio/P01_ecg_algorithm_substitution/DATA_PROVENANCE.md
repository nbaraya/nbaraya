# Data provenance
| | PTB-XL | PTB-XL+ |
|---|---|---|
| Version | 1.0.3 | 1.0.1 |
| Source | https://physionet.org/content/ptb-xl/1.0.3/ | https://physionet.org/content/ptb-xl-plus/1.0.1/ |
| Retrieved from | PhysioNet's public AWS mirror, 2026-12-28 | same |
| Licence | CC BY 4.0 | CC BY 4.0 |
| Cite | 10.1038/s41597-020-0495-6 | 10.1038/s41597-023-02153-8 |
| Contents used | Labels, age, sex, patient ID, fold | Features from 12SL, Uni-G and ECGDeli |

ECGs were recorded between October 1989 and June 1996 (dataset paper). Dates in the file are shifted at random for each patient, so they run from 1984 to 2001 and are not real dates. 21,795 ECGs from 18,868 patients were eligible; four of 21,799 lacked Uni-G features.

SHA-256 hashes are in `04_Code/data.sha256`. The four PTB-XL+ files match PhysioNet's published hashes. Raw files are not redistributed here; `04_Code/00_fetch.sh` downloads them.

**Known data issues**
- 12SL omits PR in 9.2% of ECGs; Uni-G always supplies one.
- P and T amplitude can refer to different phases of a biphasic wave in the two commercial programs.
- The 12SL secondary T-wave amplitudes (`Tp`, `T+`, `T-`) are released in microvolts although other amplitudes are in millivolts. Only the harmonised analysis uses them, after conversion. Consider telling the PTB-XL+ maintainers.
- Uni-G amplitudes above 10 mV occur in ECGs 10565 and 12251, neither in the test fold.
- Labels are cardiologist statements, some made with an automated report in view.
