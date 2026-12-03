# Production workflow

Pipeline per artifact: spec (manifest) → fact sheet / verified data → primary material →
independent evaluation → revision → full review → render → automated checks → ready.

## Roles and file ownership

| Role | Writes | Never writes |
|---|---|---|
| Curriculum manager | `curriculum/*` | artifacts |
| Content writer | `applicants/APL-*.yaml` it creates, `artifacts/<SERIES>/<ID>.yaml` it is assigned | reviews, research |
| Research/data specialist | `research/facts/<topic>.yaml`, `research/sources/<topic>.yaml`, `research/datasets/<topic>/*`, `research/institutions/*`, assigned factual artifacts | others' fact files |
| Independent evaluator | `reviews/<ID>.md` only | artifacts (it recommends; the reviser edits) |
| Revision specialist | the artifact YAML under revision | fact sheets (locked) |
| Presentation/publishing | `exports/`, `dashboard/` via `scripts/render.py` | content |

Shared registries are split into per-topic files (`research/facts/*.yaml`,
`research/sources/*.yaml`) so concurrent agents never edit the same file.
Source IDs are prefixed by topic (e.g. `SRC-AMCAS-GUIDE`, `SRC-OPP-NIH-SIP`).

## Status lifecycle
`planned → draft → in_review → revise → ready` (or `blocked` / `human_review`).
Writers set `in_review` when done. Only after an independent `pass` does the artifact
become `ready`. Every task is resumable: status lives in the YAML.

## Source registry entry format (`research/sources/<topic>.yaml`)
```yaml
- id: SRC-AMCAS-GUIDE
  organization: Association of American Medical Colleges
  title: 2027 AMCAS Applicant Guide
  url: https://...
  accessed: 2026-12-03
  cycle: "2027 AMCAS"
  supports: [amcas_personal_statement_chars, ...]
  notes: ...
```
