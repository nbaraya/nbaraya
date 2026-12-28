# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md` before the main run. Internal; not publicly preregistered.

- **Unit:** one random draw of the real training set; 40 per dataset.
- **Primary quantity:** real-patient equivalent on the AUROC scale, *n* = 500 plus 2,500 tree-generated records, tuned; four cells.
- **Interval:** 95% bootstrap over draws crossed with test patients; bounds, not extrapolation, beyond the curve.
- **Reading:** worth patients, cost, no useful gain (upper limit below 100) or inconclusive.
- **Secondary:** other sizes, methods, log loss, precision, calibration, default models, selection on test data.
- **Multiplicity:** 98.75% limits for the four primary cells; secondary cells unadjusted and descriptive.
- **Dependence:** draws share the test set and a finite pool.
- **Post hoc:** Addendum 1 of `PROTOCOL.md`.
