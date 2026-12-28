# Data provenance
| Data set | Source | Licence | Used |
|---|---|---|---|
| Hall 2018 | PLoS Biology, S1 Data, 10.1371/journal.pbio.2005143.s010 | CC BY 4.0 | 57 people, Dexcom G4 |
| Colás 2019 | PLoS One, S1 File, 10.1371/journal.pone.0225817.s001 | CC BY | 208 people, iPro |
| BIG IDEAs 1.1.2 | PhysioNet open bucket, `Dexcom_*.csv` only | ODC-By 1.0 | 16 people, Dexcom G6 |
| D1NAMO | Zenodo 5651217, `glucose.csv` of the diabetes subset only | CC BY-SA 4.0 | 9 people with type 1 diabetes |

Retrieved 2026-12-28 without account, key or agreement. BIG IDEAs files matched the published SHA-256 sums. Hashes of all files: `03_Data/snapshot_manifest.json`.

**Not used**
- Weinstock (public.jaeb.org): download asks for name, email and acceptance of terms. Not accepted on the author's behalf.
- CGMacros (PhysioNet, CC BY-NC-SA 4.0): glucose was interpolated to one minute before release, so real gaps are hidden and interpolation would be favored.

**Processing.** Colás files hold clock time only; a day was added whenever the clock went back. D1NAMO finger-stick rows were dropped and mmol/L multiplied by 18.018. "Low" and "High" were set to 40 and 400 mg/dL. Raw recordings are not in this folder.
