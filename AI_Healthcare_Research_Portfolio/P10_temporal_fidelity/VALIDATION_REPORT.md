# Validation report
**Who checked.** The same AI system that did the study, with a separately written program (`06_Validation/verify.py`). This is not verification by a second person, nor by a separate agent.

| Check | Study | Check | Agrees |
|---|---|---|---|
| Complete records, primary cycles | 5,101, 4,635 | 5,101, 4,635 | Yes |
| Real change in the 90th percentile, percentile by interpolation | 0.1196 | 0.1196 | Yes |
| Design standard error: bootstrap against stratified jackknife | 0.0684 | 0.0706 | Close, as expected |
| Mean distortion, separate trees (own tree code, 40 files) | +0.006 | +0.028 | Within chance |
| Its standard deviation | 0.086 | 0.082 | Yes |
| Mean distortion, conditioned trees | +0.001 | +0.019 | Within chance |
| Its standard deviation | 0.084 | 0.089 | Yes |
| Transmission at 0.2, separate (own splits and trend, 100 splits) | 1.03 | 1.05 (0.95 to 1.15) | Yes |
| Transmission at 0.2, conditioned | 0.71 | 0.71 (0.62 to 0.80) | Yes |

| Known answer | Expected | Found |
|---|---|---|
| Percentile of a uniform distribution | 5.75 | 5.75 |
| Perfect generator (redraws real records): transmission | 1 | 1.00 (0.93 to 1.07) |
| Broken on purpose (cycle labels scrambled before training) | 0 | 0.01 (−0.05 to 0.06) |
| No imposed trend: mean synthetic change, conditioned trees | 0 | −0.007 |
| Same, separate trees | 0 | +0.003 |
| Same, conditioned copula after correction (+0.12 before) | 0 | −0.002 |

**Faults found and corrected during the work.** (1) A seed function discarded the replicate number, so all known-trend replicates were identical. (2) Tied values in the copula were ranked in file order, which created a false trend. Both are described in `PROTOCOL.md`; affected results were discarded and rerun. A check now stops the program if replicates are identical.

**Not checked separately.** Adversarial forest, copula, TVAE, CTGAN, weighted-fit and weight-as-column variants, the fidelity measures, the whole-process bootstrap, post hoc analyses, and the reading of CDC documentation. The check used the study's variable list, exclusions and trend shape.
