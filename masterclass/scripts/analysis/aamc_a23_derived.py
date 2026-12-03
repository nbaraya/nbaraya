#!/usr/bin/env python3
"""Derived, descriptive summaries of AAMC FACTS Table A-23 and summary tables for DATA-001/002/003.

Reads only the processed CSVs written by aamc_extract_facts_tables.py and writes:
  processed/a23_selected_cell_comparisons.csv  (DATA-002 matched-rate comparisons)
  processed/a23_gpa_mix_within_mcat_band.csv    (DATA-002: who is in each MCAT column)
  processed/a23_small_cells.csv                 (DATA-001: cells with < 100 applicants)
  processed/summary_2025_2026_ratios.csv        (DATA-003: derived national ratios)
  processed/chart_snippets.yaml                 (chart arrays pasted into artifacts/DATA/*.yaml)

Everything here is arithmetic on published counts. Nothing is modelled or predicted.
Run from the project root: python3 -I scripts/analysis/aamc_a23_derived.py
"""
import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "research" / "datasets" / "aamc" / "processed"
MCAT = ["<486", "486-489", "490-493", "494-497", "498-501", "502-505", "506-509", "510-513", "514-517", ">517"]
GPA = [">3.79", "3.60-3.79", "3.40-3.59", "3.20-3.39", "3.00-3.19", "2.80-2.99", "2.60-2.79", "2.40-2.59",
       "2.20-2.39", "2.00-2.19", "<2.00"]


def num(v):
    return None if v in ("", None) else float(v)


def load_long():
    d = {}
    with open(P / "a23_mcat_gpa_grid_long.csv") as f:
        for r in csv.DictReader(f):
            d[(r["gpa_band"], r["mcat_band"])] = {
                "app": num(r["applicants"]), "acc": num(r["acceptees"]),
                "rate": num(r["acceptance_rate_pct_reported"]), "status": r["cell_status"]}
    return d


def write(name, header, rows):
    with open(P / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", P / name)


def main():
    d = load_long()
    snippets = {}

    # DATA-001 heatmaps -------------------------------------------------------
    rate = [[d[(g, m)]["rate"] for m in MCAT] for g in GPA]
    apps = [[None if d[(g, m)]["app"] is None else int(d[(g, m)]["app"]) for m in MCAT] for g in GPA]
    tips = []
    for g in GPA:
        row = []
        for m in MCAT:
            c = d[(g, m)]
            if c["status"] == "suppressed_lt10":
                row.append("fewer than 10 applicants; AAMC suppresses this cell")
            elif c["status"] == "zero_applicants":
                row.append("no applicants in this cell")
            else:
                flag = " (small cell: interpret with caution)" if c["app"] < 100 else ""
                row.append(f"{int(c['acc']):,} acceptees of {int(c['app']):,} applicants{flag}")
        tips.append(row)
    snippets["data001_rate"] = {"x": MCAT, "y": GPA, "values": rate, "tips": tips}
    snippets["data001_apps"] = {"x": MCAT, "y": GPA, "values": apps}
    small = [[g, m, int(d[(g, m)]["app"]), int(d[(g, m)]["acc"]), d[(g, m)]["rate"]]
             for g in GPA for m in MCAT if d[(g, m)]["app"] is not None and d[(g, m)]["app"] < 100]
    write("a23_small_cells.csv", ["gpa_band", "mcat_band", "applicants", "acceptees", "acceptance_rate_pct"], small)

    # DATA-002 ----------------------------------------------------------------
    lines = {g: [d[(g, m)]["rate"] for m in MCAT] for g in [">3.79", "3.60-3.79", "3.40-3.59", "3.20-3.39", "3.00-3.19", "2.80-2.99"]}
    snippets["data002_lines"] = {"x": MCAT, "series": [{"name": f"GPA {g}", "values": v} for g, v in lines.items()]}
    pairs = [  # (label, gpa, mcat) chosen to show similar observed rates in very different cells
        ("High MCAT, lower GPA", "3.20-3.39", "514-517"),
        ("High GPA, mid MCAT", ">3.79", "502-505"),
        ("Highest MCAT, lower GPA", "3.00-3.19", ">517"),
        ("Highest MCAT, mid GPA", "3.40-3.59", ">517"),
        ("High GPA, upper-mid MCAT", ">3.79", "510-513"),
        ("Mid GPA, high MCAT", "3.60-3.79", "514-517"),
    ]
    rows = []
    for lab, g, m in pairs:
        c = d[(g, m)]
        rows.append([lab, g, m, int(c["app"]), int(c["acc"]), c["rate"]])
    write("a23_selected_cell_comparisons.csv", ["label", "gpa_band", "mcat_band", "applicants", "acceptees", "acceptance_rate_pct"], rows)
    snippets["data002_pairs"] = {"x": [f"{r[0]} (GPA {r[1]}, MCAT {r[2]})" for r in rows],
                                 "series": [{"name": "Acceptance rate", "values": [r[5] for r in rows]}],
                                 "n": [r[3] for r in rows]}
    # GPA mix within selected MCAT columns: share of the column's applicants in each GPA band
    mix = []
    for m in ["506-509", "514-517", ">517"]:
        tot = sum(d[(g, m)]["app"] or 0 for g in GPA)  # suppressed cells (<10) count as 0 here
        for g in GPA:
            a = d[(g, m)]["app"]
            mix.append([m, g, None if a is None else int(a), None if a is None else round(100 * a / tot, 1), int(tot)])
    write("a23_gpa_mix_within_mcat_band.csv", ["mcat_band", "gpa_band", "applicants", "pct_of_column", "column_total_excl_suppressed"], mix)
    grp = ["3.60 or higher", "3.40-3.59", "3.20-3.39", "Below 3.20"]

    def group(g):
        return grp[0] if g in (">3.79", "3.60-3.79") else grp[1] if g == "3.40-3.59" else grp[2] if g == "3.20-3.39" else grp[3]
    ser = []
    for m in ["506-509", "514-517", ">517"]:
        tot = sum(d[(g, m)]["app"] or 0 for g in GPA)
        vals = []
        for G in grp:
            vals.append(round(100 * sum(d[(g, m)]["app"] or 0 for g in GPA if group(g) == G) / tot, 1))
        ser.append({"name": f"MCAT {m}", "values": vals})
    snippets["data002_mix"] = {"x": grp, "series": ser}

    # DATA-003 ----------------------------------------------------------------
    a72 = {}
    with open(P / "a7_2_totals_by_year.csv") as f:
        for r in csv.DictReader(f):
            a72[(r["group"], r["academic_year"])] = int(r["count"])
    years = sorted({y for _, y in a72})
    snippets["data003_trend"] = {"x": years, "series": [{"name": gname, "values": [a72[(gname, y)] for y in years]}
                                                         for gname in ["Applicants", "Acceptees", "Matriculants"]]}
    rate_rows = [[yy, a72[("Applicants", yy)], a72[("Acceptees", yy)],
                  round(100 * a72[("Acceptees", yy)] / a72[("Applicants", yy)], 1)] for yy in years]
    write("a7_2_acceptees_per_100_applicants_by_year.csv",
          ["academic_year", "applicants", "acceptees", "acceptees_per_100_applicants"], rate_rows)
    snippets["data003_rate_by_year"] = {"x": years, "series": [{"name": "Acceptees per 100 applicants",
                                                                "values": [r[3] for r in rate_rows]}]}
    y = "2025-2026"
    apps_n = 1066896
    ap, ac, ma, ft = (a72[(k, y)] for k in ["Applicants", "Acceptees", "Matriculants", "First-Time Applicants"])
    ratios = [
        ["applications_per_applicant", round(apps_n / ap, 1), "1,066,896 / 54,699 (AAMC states 19.5)"],
        ["acceptees_per_100_applicants", round(100 * ac / ap, 1), "24,300 / 54,699"],
        ["matriculants_per_100_applicants", round(100 * ma / ap, 1), "23,440 / 54,699"],
        ["matriculants_per_100_acceptees", round(100 * ma / ac, 1), "23,440 / 24,300"],
        ["matriculants_per_100_applications", round(100 * ma / apps_n, 1), "23,440 / 1,066,896"],
        ["first_time_share_of_applicants_pct", round(100 * ft / ap, 1), "41,830 / 54,699"],
    ]
    write("summary_2025_2026_ratios.csv", ["measure", "value", "computation"], ratios)
    snippets["data003_ratios"] = {r[0]: r[1] for r in ratios}

    with open(P / "chart_snippets.yaml", "w") as f:
        yaml.safe_dump(snippets, f, sort_keys=False, default_flow_style=None, width=200, allow_unicode=True)
    print("wrote", P / "chart_snippets.yaml")


if __name__ == "__main__":
    main()
