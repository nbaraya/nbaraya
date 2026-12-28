# Statistical analysis plan
Fixed in `PROTOCOL.md`, committed before any stream was simulated. Internal; not publicly preregistered.

- **Unit:** the simulated stream.
- **Primary outcome:** mean detection time over 365 days, undetected streams counted as 365.
- **Primary contrast:** maturity-window CUSUM minus delay-adjusted CUSUM; readmission model, 30 patients a day, events recorded first, odds ratio 1.5.
- **Smallest difference of interest:** 7 days.
- **Matching:** every limit gives 10% false alarms in 365 days in 4,000 no-change streams (2,000 for the learned-delay charts).
- **Interval:** 1,000 bootstrap resamples of limit-setting and test streams. Simulation error only.
- **Multiplicity:** one primary contrast; the rest is descriptive.
- **Post hoc:** 75-day window, dose of slowing, learned delay. Listed with dates in the protocol.
