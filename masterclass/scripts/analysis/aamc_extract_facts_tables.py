#!/usr/bin/env python3
"""Extract AAMC 2025 FACTS tables (A-23, A-16, A-7.2, A-1, Table 1) into tidy CSVs.

Inputs  (downloaded 2026-12-03, see research/datasets/aamc/README.md):
  research/datasets/aamc/raw/2025_FACTS_Table_A-23.xlsx
  research/datasets/aamc/raw/2025_FACTS_Table_A-16.xlsx
  research/datasets/aamc/raw/2025_FACTS_Table_A-7.2.xlsx
  research/datasets/aamc/raw/2025_FACTS_Table_A-1.xlsx
  research/datasets/aamc/raw/2025_FACTS_Table_1.xlsx
Outputs: research/datasets/aamc/processed/*.csv

Run from the project root:  python3 -I scripts/analysis/aamc_extract_facts_tables.py
The script only reads cell values (openpyxl, data_only) and asserts internal consistency
(computed rates vs AAMC-reported rates, row/column totals) so silent mis-parsing fails loudly.
"""
import csv
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "research" / "datasets" / "aamc" / "raw"
OUT = ROOT / "research" / "datasets" / "aamc" / "processed"

MCAT_BANDS = ["<486", "486-489", "490-493", "494-497", "498-501", "502-505", "506-509",
              "510-513", "514-517", ">517"]
GPA_BANDS = [">3.79", "3.60-3.79", "3.40-3.59", "3.20-3.39", "3.00-3.19", "2.80-2.99",
             "2.60-2.79", "2.40-2.59", "2.20-2.39", "2.00-2.19", "<2.00"]
GPA_LABELS_IN_FILE = ["Greater than 3.79", "3.60-3.79", "3.40-3.59", "3.20-3.39", "3.00-3.19",
                      "2.80-2.99", "2.60-2.79", "2.40-2.59", "2.20-2.39", "2.00-2.19",
                      "Less than 2.00"]


def rows(path):
    ws = openpyxl.load_workbook(path, data_only=True, read_only=True).worksheets[0]
    return [list(r) for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]


def write(name, header, data):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)
    print(f"wrote {OUT / name} ({len(data)} rows)")


def cell(v):
    """AAMC: '-' = fewer than 10 applicants (suppressed); blank = zero applicants."""
    if v is None:
        return None, "zero_applicants"
    if isinstance(v, str) and v.strip() == "-":
        return None, "suppressed_lt10"
    return float(v), "reported"


def a23():
    r = rows(RAW / "2025_FACTS_Table_A-23.xlsx")
    title = r[0][0]
    assert "A-23" in title and "2023-2024 through 2025-2026" in title, title
    long, grid_rate, grid_app, grid_acc = [], [], [], []
    for gi, glabel in enumerate(GPA_LABELS_IN_FILE + ["All Applicants"]):
        i = next(k for k, row in enumerate(r) if row[0] == glabel)
        acc, app, rate = r[i], r[i + 1], r[i + 2]
        assert acc[1] == "Acceptees" and app[1] == "Applicants" and rate[1].startswith("Acceptance rate"), glabel
        band = (GPA_BANDS + ["All"])[gi]
        rr, ra, rc = [], [], []
        for j, mband in enumerate(MCAT_BANDS + ["All"]):
            n_acc, st = cell(acc[2 + j])
            n_app, _ = cell(app[2 + j])
            pct, _ = cell(rate[2 + j])
            computed = round(100 * n_acc / n_app, 1) if (n_app and n_acc is not None) else None
            if pct is not None and computed is not None:
                assert abs(pct - computed) <= 0.11, (band, mband, pct, computed)
            long.append([band, mband, None if n_app is None else int(n_app),
                         None if n_acc is None else int(n_acc), pct, computed, st])
            rr.append(pct); ra.append(n_app); rc.append(n_acc)
        grid_rate.append([band] + rr); grid_app.append([band] + ra); grid_acc.append([band] + rc)
    # consistency: GPA-row "All" totals equal sum of grand-total column
    tot_app = sum(g[-1] for g in grid_app[:-1])
    assert tot_app == grid_app[-1][-1] == 155940, tot_app
    hdr = ["gpa_band", "mcat_band", "applicants", "acceptees", "acceptance_rate_pct_reported",
           "acceptance_rate_pct_computed", "cell_status"]
    write("a23_mcat_gpa_grid_long.csv", hdr, long)
    write("a23_acceptance_rate_pct_grid.csv", ["gpa_band"] + MCAT_BANDS + ["All"], grid_rate)
    write("a23_applicants_grid.csv", ["gpa_band"] + MCAT_BANDS + ["All"], grid_app)
    write("a23_acceptees_grid.csv", ["gpa_band"] + MCAT_BANDS + ["All"], grid_acc)


def a16():
    r = rows(RAW / "2025_FACTS_Table_A-16.xlsx")
    assert "A-16" in r[0][0]
    out, group = [], None
    for row in r[2:]:
        if row[0] in ("Applicants", "Matriculants"):
            group, years = row[0], row[2:8]
            continue
        if row[0] and str(row[0]).startswith("Total"):
            for y, v in zip(years, row[2:8]):
                out.append([group, "Count", "N", y, v])
            continue
        if row[0] and row[1] == "Mean":
            measure = row[0]
            for y, v in zip(years, row[2:8]):
                out.append([group, measure, "Mean", y, v])
        elif row[0] is None and row[1] == "SD":
            for y, v in zip(years, row[2:8]):
                out.append([group, measure, "SD", y, v])
    write("a16_mcat_gpa_means.csv", ["group", "measure", "statistic", "academic_year", "value"], out)


def a7_2():
    r = rows(RAW / "2025_FACTS_Table_A-7.2.xlsx")
    assert "A-7.2" in r[0][0]
    years = r[2][3:13]
    out, group = [], None
    for row in r[3:]:
        if row[0] and str(row[0]).strip() in ("Applicants", "First-Time Applicants", "Acceptees", "Matriculants"):
            group = str(row[0]).strip()
        if row[1] == "Total" and row[2] == "Number":
            for y, v in zip(years, row[3:13]):
                out.append([group, y, v])
    assert len(out) == 40
    write("a7_2_totals_by_year.csv", ["group", "academic_year", "count"], out)


def a1():
    r = rows(RAW / "2025_FACTS_Table_A-1.xlsx")
    assert "A-1" in r[0][0] and "2025-2026" in r[0][0]
    tot = next(row for row in r if row[0] == "Total")
    note = next(row[0] for row in r if isinstance(row[0], str) and "applications from" in row[0])
    schools = [row for row in r if isinstance(row[2], (int, float)) and row[0] != "Total" and row[1]]
    assert sum(row[2] for row in schools) == tot[2], "school applications do not sum to total"
    assert sum(row[7] for row in schools) == tot[7], "school matriculants do not sum to total"
    write("a1_2025_2026_totals.csv", ["measure", "value", "source_note"], [
        ["applications", tot[2], note],
        ["matriculants", tot[7], "Table A-1 Total row"],
        ["schools_listed", len(schools), "rows with a school name and application count"],
    ])
    write("a1_2025_2026_by_school.csv", ["state", "school", "applications", "matriculants"],
          [[row[0], row[1], row[2], row[7]] for row in schools])


def table1():
    r = rows(RAW / "2025_FACTS_Table_1.xlsx")
    assert r[0][0].startswith("Table 1")
    hdr = next(row for row in r if row[3] == "2016-2017")
    years = hdr[3:13]
    out = []
    for row in r:
        if row[0] in ("Applicants", "Matriculants", "Enrollment", "Graduates"):
            for y, v in zip(years, row[3:13]):
                out.append([row[0], y, None if isinstance(v, str) else v])
    write("table1_applicants_matriculants_enrollment_graduates.csv", ["measure", "academic_year", "count"], out)


if __name__ == "__main__":
    a23(); a16(); a7_2(); a1(); table1()
    sys.exit(0)
