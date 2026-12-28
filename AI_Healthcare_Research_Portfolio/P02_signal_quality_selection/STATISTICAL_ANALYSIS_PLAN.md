# Statistical analysis plan
Fixed in `PROTOCOL.md` before the full run. Internal; not publicly preregistered.

- **Unit:** the participant.
- **Primary outcome:** absolute error of the session mean heart rate after keeping the best 50% of windows, minus its mean over 2,000 random deletions of the same number; daily-activity data; template-correlation index; motion-subtracted spectral peak.
- **Key secondary:** selection error (ECG mean, retained minus all).
- **Interval and test:** 95% t interval; exact sign-flip permutation test. Bootstrap percentile intervals are in `results.json`.
- **Meaningful difference:** 3 bpm (judgement).
- **Datasets:** analysed separately, never pooled.
- **Multiplicity:** one primary contrast; the rest is descriptive and uncorrected.
