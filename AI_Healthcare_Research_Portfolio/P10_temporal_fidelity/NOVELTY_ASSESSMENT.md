# Novelty assessment
Written 2026-12-28, before the analysis. **Decision: MODIFY, then PROCEED.** Novelty is moderate.

**Searched.** Web search, arXiv, Crossref and PubMed on 2026-12-28: synthetic data with survey weights, synthetic NHANES, longitudinal or time-conditioned synthetic health data, trend preservation, treatment-effect preservation in synthetic trials, tail fidelity. Embase and Scopus were not searched. Most papers were read as abstracts only (`01_Literature/list.tsv` gives the reading level).

**Already known**
- Synthetic health data are routinely benchmarked on marginal fit, correlations and prediction, including on several pooled NHANES cycles (CoMedBench 2026). Good marginal fit can hide distorted relationships (2606.08903) and tails (Tail-Aware Protocol 2026).
- "Temporal fidelity" in the literature nearly always means repeated measurements within one patient (reviews 2309.12380, 2602.10643).
- Calendar-time comparison was done once at scale: COVID-19 epidemic curves were similar in original and synthetic records (Thomas 2022, 1.8 million tests). Those changes were very large and the generator was proprietary.
- Ignoring the design when synthesising a survey causes error, and remedies exist (Mathur, Si and Reiter 2024; NCHS RANDS report 2025; 2605.31440). None of these examines a change between survey rounds.
- A flexible model given a group indicator as one column among many may shrink the difference between groups (Kunzel 2019, on treatment effects; not on synthetic data).

**Not found.** Any study that (1) measures the error that synthesis adds to a design-based change between survey cycles against that change's own sampling error; (2) imposes a known trend and measures what fraction survives; or (3) compares one generator per cycle with one generator given cycle as a column.

**Modification.** With real cycles alone the true change is unknown and probably small, so agreement between real and synthetic could mean only that there was little to lose. A known-trend experiment on the same records is therefore added. It turns a benchmark into an answerable question: how much of a trend gets through?

**Different from P08 (same portfolio).** P08 asks whether intervals from enlarged synthetic data are valid for one population at one time, with simulated simple random samples. P10 uses real survey records with their design, compares two times, and studies loss of a difference, not interval width. Two generator types overlap; no result is shared.

**Do not claim.** That synthetic data in general lose trends; that survey-weighted synthesis is new; that shrinkage towards no difference is a new statistical phenomenon.

**What would make it trivial.** If every generator returned the trend in full, or if the loss were visible in any routine check. Both are tested.

## Added after the analysis (2026-12-28)
- **One further near neighbour** had been seen in the first search but not listed above: arXiv 2603.26913 scores CTGAN and TVAE on preservation of pre-intervention slopes in SHARE panel data. It does not impose a known trend or compare with sampling error in the parts we searched. It is cited.
- **Was it trivial?** No. Loss occurred in two of three generator types and depended on settings, and usual fidelity measures did not show it.
- **What the results support as new:** (1) one synthetic copy can add more error to a modest trend than the survey's sampling; (2) the share of a known trend that survives, by design; (3) loss occurs mainly for change that other recorded variables do not carry, seen also in the documented 2005-2008 HbA1c shift; (4) a one-variable repair.
- **Final decision:** PROCEED as a stand-alone paper. No merger with P08.
