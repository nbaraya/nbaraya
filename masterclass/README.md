# The Free Medical School Admissions Masterclass — artifact library

A local library of case-based medical school admissions teaching artifacts. Each one
is meant to be recorded as a single YouTube video. The curriculum plans 750 artifacts in
12 series (`curriculum/curriculum.yaml`, expanded to `curriculum/manifest.yaml`).

## Use it

```bash
pip install pyyaml markdown          # only dependencies
python3 scripts/render.py            # build exports/*.html, exports/notes/*.html, dashboard/index.html
python3 scripts/validate.py          # deterministic checks
open dashboard/index.html            # or double-click; works from file:// with no server
```

**Dashboard** (`dashboard/index.html`): search; filter by series, stage, format, status and
recorded state; open an artifact or its presenter notes; tick recorded or published; build
today's recording queue. Status is saved in your browser's localStorage.

**Artifact page** (`exports/<ID>.html`): student-facing. There are no presenter notes on this page.
- *Recording mode* (the default) hides the analysis behind reveal buttons, so you choose when conclusions appear.
  *Study mode* shows everything. Add `?mode=study` to a link to force study mode.
- *Reveal all* and *Reset* are in the top bar. *A− / A+* changes the font size.
- Essays: the **Annotations** button shows margin notes. Click a paragraph number to reveal that paragraph's notes
  and highlights. Character counts appear next to the verified limit.
- Rewrites: switch between side by side, original only and revised only, and toggle the revision notes.
- Comparisons: each version's evaluation is revealed on its own.

**Presenter notes** (`exports/notes/<ID>.html`): this page is private. It holds the recording guide (hook, objective,
discussion points, highlights, reveal sequence, caveats, key lessons), the publishing metadata, the sources and the
independent review record.

## Layout

| Path | Contents |
|---|---|
| `CLAUDE.md` | Persistent project instructions for agents |
| `curriculum/` | Curriculum definition and generated 750-entry manifest |
| `standards/` | Writing, schema, review rubric, workflow, agent briefs |
| `research/` | `sources/*.yaml` registry, `facts/*.yaml` verified facts, `datasets/`, `institutions/` |
| `applicants/` | Locked fictional applicant fact sheets |
| `artifacts/` | Canonical YAML artifacts, by series |
| `reviews/` | Independent quality review reports |
| `templates/` | CSS, page JS, dashboard template |
| `scripts/` | render, validate, build_manifest, analysis code |
| `exports/` | Generated HTML (never edit by hand) |
| `PROGRESS.md` | Current state, decisions, outstanding work |

All applicants, essays, patients, letters and outcomes are fictional educational examples.
