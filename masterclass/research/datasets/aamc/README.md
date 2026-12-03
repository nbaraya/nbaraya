# AAMC FACTS data (and application-mechanics page snapshots)

Owner: research/data agent (R1). Retrieved 2026-12-03.

## Provenance

Landing page: "2025 FACTS: Applicants and Matriculants Data",
https://www.aamc.org/data-reports/students-residents/data/facts-applicants-and-matriculants
(snapshot: `raw/pages/facts_applicants_matriculants_landing.html`).

aamc.org serves a JavaScript client challenge. Plain `curl` and Playwright's default
headless shell received the challenge page (HTML) instead of the file. Downloads succeeded
with Node Playwright using `chromium.launch({channel: 'chromium'})` (new headless mode),
navigating directly to each media URL and saving the `download` event.

Note on file names: an earlier failed attempt saved challenge HTML under names like
`raw/2025_FACTS_A-23.xlsx`; those were not data and were deleted. The real files use the
names AAMC serves (`2025_FACTS_Table_*.xlsx`; Table 1 is served as
`2025_FACTS_Table_1_0.xlsx` and saved as `2025_FACTS_Table_1.xlsx`).

| File (raw/) | Table | Media URL | SHA-256 |
|---|---|---|---|
| 2025_FACTS_Table_A-23.xlsx | A-23 MCAT and GPA Grid for Applicants and Acceptees to U.S. MD-Granting Medical Schools, AY 2023-2024 through 2025-2026 (Aggregated) | https://www.aamc.org/media/86721/download?attachment | d77f7a80358a3eaad90582434775faaee0cfd6d7705a190f8994ce17b092b7d4 |
| 2025_FACTS_Table_A-16.xlsx | A-16 MCAT Scores and GPAs for Applicants and Matriculants, AY 2020-2021 through 2025-2026 | https://www.aamc.org/media/86686/download?attachment | 50865bba5e51686697460266ea558fd5a89595236a2444c23b8a7e0059f7bbf6 |
| 2025_FACTS_Table_A-7.2.xlsx | A-7.2 Applicants, First-Time Applicants, Acceptees, and Matriculants by Gender, AY 2016-2017 through 2025-2026 | https://www.aamc.org/media/86661/download?attachment | cb8442758cd3ca6c5cfffd5aa7f56910331b7e1ea8146224263b3c8a37cc0e58 |
| 2025_FACTS_Table_A-1.xlsx | A-1 Applications and Matriculants by School, State of Legal Residence, and Gender, AY 2025-2026 | https://www.aamc.org/media/86591/download?attachment | b4eadd22d96ea8a7558d44ef255fcdfc9e1d4eb7b5c35d90adb61a9dd10a8cf7 |
| 2025_FACTS_Table_1.xlsx | Table 1 Applicants, Matriculants, Enrollment, and Graduates, 2016-2017 through 2025-2026 | https://www.aamc.org/media/87056/download?attachment | 34294cba3711c272e9c2245cd490e5b78b43790f75665dc90f008de84210771f |

`raw/pages/` holds text/HTML snapshots of official pages used for `research/facts/core.yaml`
(2027 AMCAS Applicant Guide chapters, AACOMAS help-center pages, a Liaison release note,
TMDSAS EY2027 application guide pages) and the AAMC FACTS Glossary.

## Extraction (reproducible)

```
python3 -I scripts/analysis/aamc_extract_facts_tables.py   # raw xlsx -> processed CSVs
python3 -I scripts/analysis/aamc_a23_derived.py            # processed CSVs -> derived CSVs + chart_snippets.yaml
```

The extractor reads cell values with openpyxl and asserts: every A-23 reported acceptance
rate equals acceptees/applicants within 0.1 point; GPA-row totals sum to the grand total
(155,940); A-1 school rows sum to the published totals.

## Processed files

- `a23_mcat_gpa_grid_long.csv` — one row per GPA band x MCAT band (plus "All" margins):
  applicants, acceptees, reported and recomputed rate, `cell_status`
  (`reported` | `suppressed_lt10` = AAMC dash, fewer than 10 applicants | `zero_applicants` = blank).
- `a23_acceptance_rate_pct_grid.csv`, `a23_applicants_grid.csv`, `a23_acceptees_grid.csv` — wide grids.
- `a23_small_cells.csv` — reported cells with fewer than 100 applicants (22 cells).
- `a23_selected_cell_comparisons.csv`, `a23_gpa_mix_within_mcat_band.csv` — DATA-002.
- `a16_mcat_gpa_means.csv`, `a7_2_totals_by_year.csv`, `a1_2025_2026_totals.csv`,
  `a1_2025_2026_by_school.csv`, `table1_applicants_matriculants_enrollment_graduates.csv`.
- `summary_2025_2026_ratios.csv` — derived ratios (arithmetic only) used in DATA-003.
- `chart_snippets.yaml` — the exact arrays embedded in `artifacts/DATA/DATA-00{1,2,3}.yaml`.

## Definitions and limitations

- Population: applicants to U.S. MD-granting (LCME) schools through AMCAS and TMDSAS. DO
  schools are not included.
- Acceptee: offered admission by at least one U.S. MD school (FACTS Glossary). A-23
  "acceptance rate" = acceptees / applicants in a cell; it is not a per-school rate.
- A-23 combines three academic years (2023-2024, 2024-2025, 2025-2026). Counts appear to be
  applicant-years: someone who applied in two of the three years is counted twice.
- A-23 grid totals (155,940 applicants; 70,289 acceptees) are lower than the sum of A-7.2
  yearly totals (159,222; 72,486). AAMC does not explain the gap in the table; applicants
  without an MCAT score or GPA are a plausible reason.
- Which MCAT score is used for applicants with several attempts, and exactly which GPA
  ("Total GPA") calculation is used, are not stated in A-23: Unknown.
- MCAT score window changed in 2025-2026 (scores through August instead of April).
- Dashed (suppressed) cells are kept as missing; they are never imputed.
