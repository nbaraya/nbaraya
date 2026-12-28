# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly preregistered.

- **Unit:** patient for the primary outcome.
- **Primary outcome:** proportion of patients with a positive encounter who are flagged on a positive encounter, flags for 10% of test encounters, repeated flags allowed.
- **Primary contrast:** equal-patient minus encounter weighting, logistic regression.
- **Margin:** 1 percentage point either way.
- **Interval:** 1,000 bootstrap samples of patients, thresholds recomputed, models fixed, averaged over 10 repeats of 5-fold cross-validation. Post hoc: 60 samples with refitting.
- **Key secondary:** one-flag minus repeated-flag policy; equal minus encounter weighting under one flag.
- **Multiplicity:** one primary contrast; no correction elsewhere.
