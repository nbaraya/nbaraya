# Novelty assessment
**Decision: MODIFY, then PROCEED.** The original question, whether enlarging synthetic data creates false certainty, was answered years ago. It is used as the setting and not claimed. Novelty is modest. The assessment made before the analysis is in `01_Literature/novelty_at_protocol_stage.md`.

**Already known.** Untreated intervals are too narrow. The ratio correction repairs this if the generator is correct (Raab 2018). Generator bias defeats it (Decruyenaere 2023). Health data have been enlarged up to 10 times using combining rules (El Emam 2024). Intervals can be widened by gaps seen on other tasks (Tan and Zrnic 2026).

**Not found.** (1) A separation of repairable and unrepairable loss up to 1,000 times, with generator error known exactly. (2) A test of whether one released number protects analyses outside the panel it was calculated from.

**Defensible contribution**
1. The simple correction was sufficient for the primary generator; our own prediction said otherwise.
2. Refitting the pipeline can protect less than the simple correction when the generator oversmooths.
3. A single quality number can rate a generator safe while many subgroup analyses are badly wrong. This is the most useful and least expected result.

**Do not claim.** Discovery of the problem or of the correction; that failures are common in practice; that the label is a solution.

**Limits of the search.** Web, arXiv and Crossref on 2026-12-28. No database such as Embase or Scopus. For most papers only the abstract or record was seen.
