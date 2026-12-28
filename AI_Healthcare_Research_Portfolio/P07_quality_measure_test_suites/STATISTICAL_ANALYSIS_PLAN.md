# Statistical analysis plan
Fixed in `PROTOCOL.md` before any fault was evaluated. Internal; not publicly preregistered.

- **Unit:** the fault.
- **Primary outcome:** share of verified systematic faults detected by constructed patients, minus the share detected by the same number of random Synthea patients, patient-level comparison.
- **Random patients:** exact probability that a draw without replacement contains a revealing patient.
- **Interval:** 2,000 bootstrap samples of faults, stratified by measure. Describes variation among faults of these kinds.
- **Meaningful difference:** 10 percentage points.
- **Sensitivity analyses:** unwitnessed faults counted as missed; near-single-token realistic faults removed.
- **Multiplicity:** one primary contrast; the rest is descriptive.
