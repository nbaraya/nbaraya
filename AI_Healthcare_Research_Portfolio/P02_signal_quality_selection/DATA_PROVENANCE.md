# Data provenance
| | PPG-DaLiA | Wrist PPG During Exercise |
|---|---|---|
| Source | https://archive.ics.uci.edu/dataset/495/ppg+dalia | https://physionet.org/content/wrist/1.0.0/ (AWS mirror) |
| DOI | 10.24432/C53890 | 10.13026/C2PQ1X |
| Licence | CC BY 4.0 | Open Data Commons Attribution 1.0 |
| People | 15 | 8 |
| Main windows | 16,181 (36.0 h) | 836 (1.9 h) |
| Used | Wrist BVP 64 Hz, wrist acceleration 32 Hz, activity, ECG heart rate, R peaks | PPG and wide-range acceleration 256 Hz (reduced to 64 Hz), R peaks |

**Integrity.** `04_Code/data.sha256` lists hashes of every file. The PhysioNet signal, header and annotation files matched its published checksums.

**Handling.** PPG-DaLiA is distributed as Python pickles, which can run code when opened; `01_extract.py` reads them with a restricted loader. Raw data are not in this folder.

**Synchronisation.** PPG-DaLiA was aligned by its authors using a double tap. In every recording, clean PPG windows matched the ECG best at a shift of 2 seconds or less. In the exercise data, both devices share a start time according to the authors; the spectrograms showed alignment wherever a pulse was visible, but a numerical check was not possible in most records.

**Reference.** The supplied ECG labels agreed within 0.5 bpm with rates recalculated from the supplied R peaks in 99.6% of windows; 64 differed. The differences were not investigated one by one.

**Polarity.** Both PPG traces were inverted so that pulses point upward, based on three development participants.
