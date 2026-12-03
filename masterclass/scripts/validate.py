#!/usr/bin/env python3
"""Deterministic artifact checks.

Checks: YAML parses; required fields; ID/filename match; duplicate IDs; known section types;
two alt titles; presenter notes complete (3-5 key lessons); fictional label when applicants
are referenced; applicant fact sheets exist; source IDs exist in registry; character limits
on essays/rewrites/variants that declare char_limit_fact; highlight substrings exist;
related IDs exist in manifest; prohibited phrases (reported as warnings); directory entries
have all fields; chart shapes consistent; ready artifacts have a passing review block.

Usage: python3 scripts/validate.py [ID ...]   (exit code 1 on any error)
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render import essay_chars, char_count, FACTS, SOURCES  # noqa: E402

REQUIRED = ["id", "series", "title", "format", "stage", "status", "fictional", "summary", "metadata",
            "presenter_notes", "sections"]
META = ["alt_titles", "thumbnail", "youtube_description", "duration_min", "audience", "objective", "related"]
PN = ["hook", "objective", "discussion_points", "highlight", "reveal_sequence", "caveats", "key_lessons"]
TYPES = {"text", "callout", "questions", "essay", "rewrite", "variants", "critique", "dossier", "table",
         "timeline", "decision_tree", "directory", "chart", "html"}
PHRASES = ["profound impact", "intersection of science and compassion", "tapestry", "passion for helping others",
           "lifelong dream", "transformative power of medicine", "solidified my desire", "bridging the gap",
           "voice to the voiceless", "meaningful difference"]
DIMS = ["accuracy", "educational_depth", "realism", "specificity", "originality", "nuance", "actionability",
        "integrity", "presentation"]


def main(ids):
    manifest = yaml.safe_load(open(ROOT / "curriculum" / "manifest.yaml"))
    mids = {e["id"] for e in manifest["artifacts"]}
    errors, warns = [], []
    seen = {}
    files = sorted((ROOT / "artifacts").rglob("*.yaml"))
    for p in files:
        try:
            a = yaml.safe_load(open(p))
        except Exception as e:  # noqa: BLE001
            errors.append(f"{p.name}: YAML error {e}")
            continue
        aid = a.get("id")
        if aid in seen:
            errors.append(f"duplicate id {aid} in {p} and {seen[aid]}")
        seen[aid] = p
        if ids and aid not in ids:
            continue
        E = lambda m: errors.append(f"{aid}: {m}")  # noqa: E731
        W = lambda m: warns.append(f"{aid}: {m}")  # noqa: E731
        if p.stem != aid:
            E(f"filename {p.name} does not match id")
        if aid not in mids:
            E("id not in curriculum manifest")
        for k in REQUIRED:
            if k not in a or a[k] in (None, "", []):
                if not (k == "fictional" and a.get(k) is False):
                    E(f"missing {k}")
        m = a.get("metadata") or {}
        for k in META:
            if not m.get(k):
                E(f"metadata.{k} missing")
        if len(m.get("alt_titles") or []) != 2:
            E("metadata.alt_titles must have exactly two titles")
        for r in m.get("related") or []:
            if r not in mids:
                W(f"related id {r} not in manifest")
        pn = a.get("presenter_notes") or {}
        for k in PN:
            if not pn.get(k):
                E(f"presenter_notes.{k} missing")
        kl = pn.get("key_lessons") or []
        if not 3 <= len(kl) <= 5:
            W(f"presenter_notes.key_lessons has {len(kl)} items (expected 3-5)")
        for apl in a.get("applicants") or []:
            if not (ROOT / "applicants" / f"{apl}.yaml").exists():
                E(f"applicant fact sheet {apl} missing")
        if a.get("applicants") and not a.get("fictional"):
            E("references applicants but fictional is not true")
        for sid in a.get("sources") or []:
            if sid not in SOURCES:
                E(f"source {sid} not in research/sources registry")
        has_q = False
        for i, s in enumerate(a.get("sections") or []):
            t = s.get("type")
            where = f"section {i} ({s.get('heading', t)})"
            if t not in TYPES:
                E(f"{where}: unknown type {t}")
                continue
            if t == "questions":
                has_q = True
            key = s.get("char_limit_fact")
            if key and key not in FACTS:
                E(f"{where}: char_limit_fact {key} not in research/facts")
            limit = (FACTS.get(key) or {}).get("value") if key else None
            if t == "essay":
                n = essay_chars([pp["text"] for pp in s.get("paragraphs", [])])
                if limit and n > limit:
                    E(f"{where}: essay {n} chars exceeds {limit}")
                for j, pp in enumerate(s.get("paragraphs", [])):
                    for an in pp.get("annotations") or []:
                        h = an.get("highlight")
                        if h and h not in pp["text"]:
                            W(f"{where} ¶{j+1}: highlight not found: {h[:50]!r}")
            if t == "rewrite" and limit:
                for side in ("original", "revised"):
                    n = essay_chars([pp.get(side) or "" for pp in s.get("pairs", [])])
                    if side == "revised" and n > limit:
                        E(f"{where}: revised {n} chars exceeds {limit}")
            if t == "variants" and limit:
                for it in s.get("items", []):
                    n = char_count(it.get("text") or "")
                    if n > limit and not it.get("over_limit_ok"):
                        E(f"{where}: variant {it.get('label')} {n} chars exceeds {limit}")
            if t == "directory":
                fields = s.get("fields") or []
                for e in s.get("entries", []):
                    for f in fields:
                        if f not in e or e[f] in (None, ""):
                            E(f"{where}: entry {e.get('program')} missing field {f}")
                    link = str(e.get("link", ""))
                    if link not in ("Unknown",) and not link.startswith("http"):
                        W(f"{where}: entry {e.get('program')} link not a URL")
            if t == "chart":
                if not s.get("question"):
                    E(f"{where}: chart missing question")
                if s.get("chart") == "heatmap":
                    if len(s["values"]) != len(s["y"]) or any(len(r) != len(s["x"]) for r in s["values"]):
                        E(f"{where}: heatmap shape mismatch")
                elif s.get("chart") in ("bar", "line"):
                    for se in s.get("series", []):
                        if len(se["values"]) != len(s["x"]):
                            E(f"{where}: series {se['name']} length mismatch")
        if not has_q:
            W("no viewer questions section")
        # prohibited phrases outside deliberately weak samples are judged by reviewers; report counts
        txt = yaml.safe_dump(a.get("sections"), allow_unicode=True).lower()
        hits = [ph for ph in PHRASES if ph in txt]
        if hits:
            W(f"contains watch-list phrases (ok only in weak samples/analysis): {', '.join(hits)}")
        if a.get("fictional"):
            pass  # page-level fiction banner is added by the renderer
        rv = a.get("review") or {}
        if a.get("status") == "ready":
            if rv.get("verdict") != "pass":
                E("status ready but review verdict is not pass")
            for d, v in (rv.get("scores") or {}).items():
                if v < 4:
                    E(f"status ready but review score {d}={v} < 4")
                if not (rv.get("comments") or {}).get(d):
                    E(f"review score {d} lacks a specific comment")
        if a.get("status") == "ready" and not (ROOT / "reviews" / f"{aid}.md").exists():
            E("ready but reviews/<ID>.md missing")
    for f in sorted((ROOT / "research" / "facts").glob("*.yaml")):
        for k, v in (yaml.safe_load(open(f)) or {}).items():
            if isinstance(v, dict) and v.get("source") and v["source"] not in SOURCES:
                errors.append(f"fact {k}: source {v['source']} missing from registry")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"{len(seen)} artifact file(s); {len(errors)} error(s), {len(warns)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
