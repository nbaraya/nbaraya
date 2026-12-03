# The Free Medical School Admissions Masterclass — project instructions

A library of ~750 case-based medical school admissions teaching artifacts, one per
YouTube video. Everything lives in `masterclass/` (the repository root README is the
owner's GitHub profile README — do not overwrite it).

## Read before producing anything
- `standards/writing-and-content.md` — educational principles, fiction rules, feedback format
- `standards/artifact-schema.md` — the YAML format every artifact must follow
- `standards/review-rubric.md` — independent review dimensions and auto-fail conditions
- `standards/production-workflow.md` — who writes which files, and the pipeline

## Hard rules
- YAML in `artifacts/` and `applicants/` is canonical. Never hand-edit `exports/` or `dashboard/index.html`.
- Fact sheet first (`applicants/APL-*.yaml`), locked. Rewrites never invent facts.
- Label all fiction. Never imply a fictional essay was accepted anywhere.
- Real-world facts only via `research/facts/*.yaml` + `research/sources/*.yaml`, with access dates.
  Unknown = "Unknown". Never invent deadlines, stipends, prompts, statistics or URLs.
- No admissions guarantees; no probability scores; distinguish association from causation.
- One agent owns one set of files at a time (see the workflow doc). Do not edit others' files.

## Commands
- `python3 scripts/build_manifest.py` — regenerate curriculum/manifest.yaml from curriculum/curriculum.yaml
- `python3 scripts/validate.py [ID...]` — deterministic checks (schema, fields, char limits, phrases, links, sources)
- `python3 scripts/render.py [ID...]` — render exports + dashboard
- Open `dashboard/index.html` in a browser.
