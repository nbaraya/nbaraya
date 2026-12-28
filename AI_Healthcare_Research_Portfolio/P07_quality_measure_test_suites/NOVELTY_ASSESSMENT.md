# Novelty assessment
**Decision: PROCEED.**

**Already known.** Boundary-value testing often beats random testing, and mutation testing is decades old. Both have been applied in health informatics to cancer-registry rules (Laaber 2023, 2024). Synthea does not model departures from good care (Chen 2019). US certification already uses designed patients, chosen for coverage of the logic (Cypress).

**Not found.** Mutation testing of quality-measure logic, or any measurement of how well realistic synthetic populations expose software faults compared with constructed patients.

**Defensible contribution.** (1) A direct comparison at matched size. (2) Evidence that rate-only comparison hides faults. (3) Evidence that covering all of the logic does not mean faults are found. (4) A reusable set of measures, faults and scoring code.

**Do not claim.** That boundary testing is new, or that these detection rates apply to certified measures or hospital software.

**Search limits.** Structured queries to a bibliographic index, PubMed, arXiv and Crossref on 2026-12-28. ONC's Cypress resources page was read: its designed patients target at least 95% of logic pathways and are not meant to be exhaustive. The Cypress user guide, its test patients and measure developers' grey literature were not reviewed. **Do this before submission.**
