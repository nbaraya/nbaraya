# Statistical analysis plan
Fixed in `PROTOCOL.md` before models were fitted to real labels. Internal; not publicly preregistered.

- **Unit:** the patient.
- **Primary outcome:** among patients with two or more ECGs, share with every ECG referred, minus the share expected if the same number of ECGs were referred at random, at a 20% referral rate.
- **Interval:** 2,000 patient bootstrap resamples, threshold recalculated each time; models not refitted.
- **Smallest excess of interest:** 3 percentage points.
- **Case mix:** random allocation within progressively finer groups, then a model with all recorded variables.
- **Multiplicity:** one primary contrast; the rest is descriptive.
- **Post hoc items** are listed at the end of `PROTOCOL.md` and labelled in the paper.
