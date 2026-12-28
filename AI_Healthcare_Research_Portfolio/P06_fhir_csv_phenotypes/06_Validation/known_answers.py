"""Known-answer cases for feasibility.criteria. Usage: known_answers.py OUT.json"""
import sys, json, os
out = sys.argv[1]; sys.argv = ["x", "w", "o"]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../04_Code"))
from feasibility import criteria, STEPS, T2D, A1C; from datetime import date
ix = date(2025, 1, 1); full = set(STEPS); none = set()
def p(**k): return {**dict(birth="1960-01-01", death="", cond=[(T2D, "2010-01-01", "", True)], med=[("2020-01-01T00:00:00Z", "", True, False)], enc=[("2024-06-01T10:00:00Z", "2024-06-01T10:30:00Z", "A")], obs=[(A1C, "2024-06-01T10:00:00Z", 8.0)]), **k}
S = "SCREEN_diabetes"; T = [
 ("eligible", p(), none, S, True), ("eligible, harmonised", p(), full, S, True), ("A1c below 7", p(obs=[(A1C, "2024-06-01T10:00:00Z", 6.9)]), full, S, False),
 ("A1c 6.96 unrounded", p(obs=[(A1C, "2024-06-01T10:00:00Z", 6.96)]), none, S, False), ("A1c 6.96 rounded", p(obs=[(A1C, "2024-06-01T10:00:00Z", 6.96)]), full, S, True),
 ("turned 76 on index", p(birth="1949-01-01"), full, S, False), ("turns 76 next day", p(birth="1949-01-02"), full, S, True), ("died", p(death="2024-12-01T00:00:00Z"), full, S, False),
 ("drug stopped after index, by status", p(med=[("2020-01-01T00:00:00Z", "2025-06-01T00:00:00Z", False, False)]), none, S, False), ("drug stopped after index, by interval", p(med=[("2020-01-01T00:00:00Z", "2025-06-01T00:00:00Z", False, False)]), full, S, True),
 ("drug by reference, naive", p(med=[("2020-01-01T00:00:00Z", "", True, True)]), none, S, False), ("drug by reference, resolved", p(med=[("2020-01-01T00:00:00Z", "", True, True)]), full, S, True),
 ("recent SNF, naive", p(enc=p()["enc"]+[("2024-11-01T00:00:00Z", "2024-11-09T00:00:00Z", "S")]), none, S, True), ("recent SNF, harmonised", p(enc=p()["enc"]+[("2024-11-01T00:00:00Z", "2024-11-09T00:00:00Z", "S")]), full, S, False),
 ("evening result, local date in window", p(obs=[(A1C, "2025-01-01T21:00:00-05:00", 8.0)]), none, S, True), ("evening result, UTC date after index", p(obs=[(A1C, "2025-01-01T21:00:00-05:00", 8.0)]), full, S, False)]
bad = [n for n, q, on, k, w in T if criteria(q, ix, on)[k] != w]; json.dump(dict(cases=len(T), failed=bad), open(out, "w")); print(len(T), "cases; failed:", bad); sys.exit(bool(bad))
