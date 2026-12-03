#!/usr/bin/env python3
"""Expand curriculum/curriculum.yaml into curriculum/manifest.yaml (one entry per artifact).

Pilot items keep their fixed IDs; other slots are numbered sequentially per series prefix,
skipping IDs already used. Re-running is deterministic.
"""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    cur = yaml.safe_load(open(ROOT / "curriculum" / "curriculum.yaml"))
    entries = []
    total = 0
    for s in cur["series"]:
        prefix = s["prefix"]
        fixed = {t["id"] for ss in s["subseries"] for t in ss.get("topics", []) if isinstance(t, dict)}
        n = 0

        def next_id():
            nonlocal n
            while True:
                n += 1
                cid = f"{prefix}-{n:03d}"
                if cid not in fixed:
                    return cid
        for ss in s["subseries"]:
            topics = ss.get("topics", [])
            for i in range(ss["count"]):
                if i < len(topics):
                    t = topics[i]
                    if isinstance(t, dict):
                        aid, title, status = t["id"], t["title"], "pilot"
                    else:
                        aid, title, status = next_id(), str(t), "planned"
                else:
                    aid, title, status = next_id(), f"Open slot — {ss['name']} #{i + 1}", "planned"
                entries.append({"id": aid, "series": s["name"], "subseries": ss["name"], "title": title,
                                "format": ss["format"], "stage": ss["stage"], "status": status})
            total += ss["count"]
            if len(topics) > ss["count"]:
                raise SystemExit(f"{ss['name']}: more topics ({len(topics)}) than allocation ({ss['count']})")
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids)), "duplicate IDs"
    yaml.safe_dump({"total": total, "artifacts": entries}, open(ROOT / "curriculum" / "manifest.yaml", "w"),
                   sort_keys=False, allow_unicode=True, width=120)
    print(f"manifest: {total} artifacts")


if __name__ == "__main__":
    main()
