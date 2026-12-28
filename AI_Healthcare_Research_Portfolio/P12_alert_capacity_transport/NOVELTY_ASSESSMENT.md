# Novelty assessment
**Decision: PROCEED** (two proposals merged).

**Already known.** Sepsis models lose accuracy in new hospitals (Wong 2021, Moor 2023). Alert volumes differ between hospitals (Wong 2021, 24 hospitals). Repeats can be muted (Hyland 2020, Tuttle 2026). Capacity limits reduce benefit (Jung 2021, Mišić 2021). Models can be compared at a fixed alert rate (Jin 2026).

**Not found.** A study that moves a tuned threshold and repeat-alert rule together between hospitals, reports the workload that results, and separates which part needs re-tuning and how many local patients that takes; or a comparison of review orders after such a move.

**Defensible contribution.** (1) Workload error in both directions, with opposite signs. (2) Threshold re-tuning alone suffices when the rule is sound, and needs no labels. (3) Review order matters mainly when a misplaced threshold floods the queue.

**Closest threat.** Jin 2026 uses the same data, both transfer directions and a fixed alert rate, but by our reading reports the alert rate only for MIMIC-IV and has no cooldown. **Read it in full before submission.** Also locate ARBITER (IEEE Internet of Things Journal 2026, 10.1109/jiot.2026.3761824): its title mentions alert-budget control for sepsis on heterogeneous monitoring; no abstract was available to us.

**Search limits.** Searches on 2026-12-28; no subscription databases; many papers read as abstracts or machine extracts.
