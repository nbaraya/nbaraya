# Statistical analysis plan
Fixed in `02_Protocol/PROTOCOL_v1.0.md`. Internal; not publicly registered; not in git before the results.

- **Unit:** the participant; episodes averaged within participant.
- **Primary outcome:** excess absolute error integrated over two hours after reconnection, mg/dL·h.
- **Primary setting:** 60-minute outage, 30-minute forecast, 60-minute window, gradient boosting, all test participants.
- **Primary contrast:** interpolation minus waiting.
- **Missing forecast:** scored as if the current reading were the forecast. Also reported: issued forecasts only; break-even charge.
- **Interval:** bootstrap of participants within data set, 4,000 samples.
- **Multiplicity:** one primary contrast; the rest is descriptive, with no hypothesis tests.
- **Post hoc:** listed in Addendum 1 of `PROTOCOL.md`.
