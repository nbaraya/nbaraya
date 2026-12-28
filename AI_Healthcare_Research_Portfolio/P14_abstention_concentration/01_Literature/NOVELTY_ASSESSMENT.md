# P14 novelty assessment (2026-12-28)
Sources: web search (5 queries), OpenAlex (13), arXiv API (10), PubMed (1). A search of this size can miss work, and most papers were read as abstracts only.

**Already established**
- Per-recording uncertainty referral, including on PTB-XL (leibig2017, barandas2024, barbierato2026).
- Abstention can be uneven across *groups* (jones2020, cresswell2024).
- The "same person fails everywhere, relative to chance" metric (bommasani2022, toups2023, bommasani2026). We must not claim to have invented this construct.
- One medical paper reports the share of individuals with frequent abstention (bilionis2026), by subgroup, without a chance benchmark.

**Not found**
- Patient-level concentration of uncertainty referral measured against chance with recording-count standardisation, decomposed by case mix, linked to error, and tested against patient-aware policies.

**Risk.** That uncertainty is correlated within a patient is unsurprising. A paper reporting only that would be weak. The contribution rests on (a) the size after conditioning, (b) whether these are the patients the model gets wrong, (c) what a patient-aware policy changes.

**Decision: MODIFY, then PROCEED.** Reframed from "does clustering exist?" to "how much remains after case mix, is it warranted by error, and is it avoidable?"
