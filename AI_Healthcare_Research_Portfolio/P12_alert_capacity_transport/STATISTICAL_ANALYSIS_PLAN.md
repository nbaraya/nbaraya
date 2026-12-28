# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly preregistered.

- **Unit:** patient (one intensive care record).
- **Primary outcome:** budget-adjusted timely detection at 20 alerts per 100 patient-days; if workload W exceeds budget B, each alert is reviewed with probability B/W.
- **Primary comparison:** unchanged minus both re-tuned, each direction separately, no pooling. A general claim needs both.
- **Interval:** 2,000 paired bootstrap samples of test patients; model and policy fixed. Five further random divisions show other variation.
- **Meaningful difference:** 5 percentage points.
- **Queue:** 200 replicates (100 for other capacities), each resampling patients and arrivals; percentile ranges.
- **Multiplicity:** two primary contrasts, one per direction; the rest is descriptive.
