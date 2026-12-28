# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md` before any model was fitted. Internal; not publicly preregistered.

- **Unit:** test-fold ECG; uncertainty resampled by patient.
- **Primary outcome:** share of ECGs whose decision changes when the measurement program changes, minus the share that changes when the model is refitted (20 bootstrap refits). Averaged over five diagnoses and two directions.
- **Interval:** 2,000 patient-cluster bootstrap resamples, percentile method, models held fixed.
- **Smallest excess of interest:** 2 percentage points.
- **Multiplicity:** one primary contrast; everything else is descriptive.
- **Missing values:** left missing for tree models; training-median imputation for logistic regression.
- **Added after results were seen:** harmonised definitions, any-of-five refit comparator, changes by distance from threshold, interval for joint training. Labelled *post hoc* in the paper.
