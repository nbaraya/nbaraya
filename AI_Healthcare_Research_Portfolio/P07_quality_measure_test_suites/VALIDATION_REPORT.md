# Validation report
**Who checked.** A separate AI agent wrote the second implementation from the specification. The detection check was separately coded by the main AI system. Neither is verification by a second person.

| Check | Result |
|---|---|
| Hand-specified cases | 67 of 67 pass |
| Two implementations, 50,000 random patients per measure | 0 disagreements |
| Realistic faults: all load and change some results | 112 of 112 (their author's test) |

**Main results, recomputed without the study's analysis code**, taking expected results from the second implementation and simulating 500 draws

| | Study | Check |
|---|---|---|
| Systematic, constructed | 97.2% | 97.2% |
| Systematic, random | 50.5% | 50.5% |
| Systematic, whole population | 80.9% | 80.9% |
| Realistic, constructed | 91.8% | 91.8% |
| Realistic, random | 24.5% | 24.7% |
| Realistic, whole population | 59.1% | 59.1% |

**Shared pieces.** The check used the same fault definitions, the same patients and the same count of verified faults.

**Undefined inputs.** The specification does not cover reversed dates, inpatient stays with no end, or missing laboratory values; the implementations differ or fail on these. See `06_Validation/spec_ambiguities.md`.

**Not checked independently:** rate-only comparison, eligible-only and hybrid strategies, logic coverage, confidence intervals, figures.
