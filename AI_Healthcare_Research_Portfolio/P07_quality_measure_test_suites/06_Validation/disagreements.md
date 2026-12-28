# Independent versus reference implementation
Run: `compare_implementations.py` (seed 20250707). `independent_measures.py` was not changed after `measures.py` was opened
(sha256 2d0a87e4242d48b24f3325bead4822dc6d83ee6de0741e74ea98493f70ad64f6).

## Well-formed patients: no disagreements
0 of 3,000 random patients per measure, and 0 of a further 50,000 per measure. Half or more of M1, M4 and M5 patients
were not eligible (or had no index stay), so agreement on the later steps rests on fewer patients: in the 3,000, 545 (M1), 1,339 (M2),
2,429 (M3), 843 (M4), 1,061 (M5) and 1,536 (M6) got past eligibility.
Before this run the generator was changed once (more visits, more stays around New Year) to raise those numbers; the first version also gave 0.
The generator produces only records with end >= start, encounter end days present, and numeric values.

## Inputs the specification leaves undefined: differences found by hand
Birth is 15 Jun 1965 in each; other lists are empty unless shown.

| Case | Minimal patient | Independent | Reference |
|---|---|---|---|
| Condition ends before it starts, both in MY | M3; `cond=[(DM, 1 May 2025, 1 Apr 2025)]` | NOT_ELIGIBLE | NOT_MET |
| Inpatient stay with no end day | M5; `enc=[(1 Mar 2025, None, inpatient)]` | (0, 0) | TypeError |
| Same, in M2 | eligible, BP 120/70 on 1 Apr 2025, stay from 1 Mar 2025 with no end | NOT_MET | TypeError |
| Observation with no value | M1; eligible, `obs=[(HBA1C, 1 May 2025, None)]` | MET | TypeError |

The first follows from "active on any day in MY": an inverted record has no active day, but the reference compares
start and end with the year separately. The M5 error arises where the discharge day is compared with the year.
None of these is an error for input that matches the specification's patient record.
