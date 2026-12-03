#!/usr/bin/env python3
"""Render YAML artifacts into presentation-ready HTML.

Outputs
  exports/<ID>.html          student-facing page (recording + study modes, no presenter notes)
  exports/notes/<ID>.html    presenter notes, publishing metadata, sources, review record
  dashboard/index.html       production dashboard (all planned + completed artifacts)

Usage: python3 scripts/render.py [ID ...]
"""
import html
import json
import re
import sys
from pathlib import Path

import markdown as mdlib
import yaml

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "artifacts"
EXP = ROOT / "exports"
NOTES = EXP / "notes"
TPL = ROOT / "templates"

CSS = (TPL / "base.css").read_text()
JS = (TPL / "artifact.js").read_text()


def load_yaml(p):
    with open(p) as f:
        return yaml.safe_load(f)


FACTS = {}
def _safe(p):
    try:
        return load_yaml(p)
    except yaml.YAMLError as e:
        print(f"SKIP {p}: YAML error: {str(e).splitlines()[0]}", file=sys.stderr)
        return None


for _p in sorted((ROOT / "research" / "facts").glob("*.yaml")):
    FACTS.update(_safe(_p) or {})
SOURCES = {}
for _p in sorted((ROOT / "research" / "sources").glob("*.yaml")):
    for s in _safe(_p) or []:
        SOURCES[s["id"]] = s

esc = html.escape


def md(text):
    if text is None:
        return ""
    text = str(text)
    text = re.sub(r"==(.+?)==", r"<mark>\1</mark>", text)
    return mdlib.markdown(text, extensions=["tables", "sane_lists"])


def md_inline(text):
    out = md(text)
    m = re.fullmatch(r"<p>(.*)</p>", out.strip(), re.S)
    return m.group(1) if m else out


def char_count(text):
    return essay_chars(re.split(r"\n\s*\n", str(text).strip()))


def essay_chars(paragraphs):
    texts = [p.strip() for p in paragraphs if p and p.strip()]
    # Convention: characters including spaces; one character per paragraph break.
    return sum(len(t) for t in texts) + max(0, len(texts) - 1)


def fact_limit(key):
    if not key:
        return None, None
    f = FACTS.get(key)
    if not f:
        return None, None
    return f.get("value"), f


def count_html(n, limit_key):
    limit, f = fact_limit(limit_key)
    if limit:
        over = " over" if n > limit else ""
        src = f.get("label", limit_key)
        return f'<span class="count{over}" title="{esc(src)}">{n:,} / {limit:,} characters</span>'
    return f'<span class="count">{n:,} characters</span>'


def gate(sec):
    lbl = esc(sec.get("reveal_label") or ("Reveal: " + sec.get("heading", "analysis")))
    return f'<div class="reveal-gate"><button>{lbl}</button></div>'


# ---------------------------------------------------------------- section renderers

def r_text(s):
    return f'<div class="md">{md(s.get("body"))}</div>'


def r_callout(s):
    kind = s.get("kind", "principle")
    labels = {"fiction": "Fictional educational example", "caution": "Caution",
              "principle": "Principle", "data": "About the data"}
    return (f'<div class="callout {esc(kind)}"><span class="lbl">{esc(s.get("label") or labels.get(kind, kind))}</span>'
            f'<div class="md">{md(s.get("body"))}</div></div>')


def r_questions(s):
    items = "".join(f"<li>{md_inline(q)}</li>" for q in s.get("items", []))
    return f'<ol class="questions">{items}</ol>'


def apply_highlights(text_html, annos):
    for a in annos:
        h = a.get("highlight")
        if not h:
            continue
        he = esc(h, quote=False)
        if he in text_html:
            text_html = text_html.replace(he, f'<mark class="hl {esc(a.get("kind","note"))}">{he}</mark>', 1)
    return text_html


def r_essay(s):
    paras = s.get("paragraphs", [])
    rows = []
    any_anno = any(p.get("annotations") for p in paras)
    for i, p in enumerate(paras, 1):
        annos = p.get("annotations") or []
        txt = esc(p["text"].strip(), quote=False)
        txt = apply_highlights(txt, annos)
        txt = "".join(f"<p>{seg}</p>" for seg in txt.split("\n\n"))
        txt = txt.replace("\n", " ")
        notes = ""
        if annos:
            items = "".join(
                f'<div class="anno {esc(a.get("kind","note"))}"><span class="t">{esc(a.get("title",""))}</span>'
                f'<div class="md">{md(a.get("body"))}</div></div>' for a in annos)
            notes = (f'<div class="para-notes"><div class="anno-closed">¶{i} — {len(annos)} '
                     f'annotation{"s" if len(annos)!=1 else ""} (click to open)</div>{items}</div>')
        else:
            notes = '<div class="para-notes"></div>'
        cls = "pnum has" if annos else "pnum"
        rows.append(f'<div class="para-row"><span class="{cls}">{i}</span><div class="para-text">{txt}</div>{notes}</div>')
    n = essay_chars([p["text"] for p in paras])
    tools = ""
    if any_anno:
        tools = ('<div class="essay-tools"><button class="btn" data-act="annotate">Annotations</button>'
                 '<button class="btn" data-act="openall">Open all annotations</button>'
                 '<span class="count">Click a paragraph number to reveal its notes</span></div>')
    label = esc(s.get("label", ""))
    return (f'<div class="essay"><div class="essay-label"><span>{label}</span>{count_html(n, s.get("char_limit_fact"))}</div>'
            f'{tools}<div style="padding-left:1.9rem">{"".join(rows)}</div></div>')


def para_html(t):
    if not t or not str(t).strip():
        return None
    return "".join(f"<p>{md_inline(seg)}</p>" for seg in str(t).strip().split("\n\n"))


def r_rewrite(s):
    pairs = s.get("pairs", [])
    rows = []
    for p in pairs:
        o, r = para_html(p.get("original")), para_html(p.get("revised"))
        rows.append("<tr>"
                    + (f'<td class="col-orig">{o}</td>' if o else '<td class="col-orig empty">(no corresponding original text)</td>')
                    + (f'<td class="col-rev">{r}</td>' if r else '<td class="col-rev empty">(removed in revision)</td>')
                    + "</tr>")
        if p.get("note"):
            rows.append(f'<tr class="note"><td colspan="2"><div>{md_inline(p["note"])}</div></td></tr>')
    no = essay_chars([p.get("original") or "" for p in pairs])
    nr = essay_chars([p.get("revised") or "" for p in pairs])
    key = s.get("char_limit_fact")
    head = (f'<tr><th class="col-orig">{esc(s.get("original_label","Original"))} · {count_html(no, key)}</th>'
            f'<th class="col-rev">{esc(s.get("revised_label","Revised"))} · {count_html(nr, key)}</th></tr>')
    tools = ('<div class="rw-tools"><span class="seg"><button class="btn on" data-view="both">Side by side</button>'
             '<button class="btn" data-view="original">Original only</button>'
             '<button class="btn" data-view="revised">Revised only</button></span> '
             '<button class="btn" data-act="notes">Revision notes</button></div>')
    out = f'<div class="rw-wrap">{tools}<table class="rw hide-notes">{head}{"".join(rows)}</table></div>'
    ch = s.get("changes")
    if ch:
        trs = "".join(f"<tr><td>{md_inline(c.get('change'))}</td><td>{md_inline(c.get('why'))}</td>"
                      f"<td>{md_inline(c.get('fact_basis',''))}</td></tr>" for c in ch)
        out += ('<h3>Revision decisions</h3><table class="data"><tr><th>Change</th><th>Why</th>'
                f'<th>Fact-sheet basis</th></tr>{trs}</table>')
    return out


def r_variants(s):
    out = []
    key = s.get("char_limit_fact")
    for it in s.get("items", []):
        cnt = count_html(char_count(it.get("text", "")), key) if (key or s.get("show_counts")) else ""
        verdict = f'<span class="verdict">{esc(it["verdict"])}</span>' if it.get("verdict") else ""
        ev = it.get("evaluation")
        btn = '<button class="btn v-btn">Reveal evaluation</button>' if ev else ""
        meta = f'<div class="md" style="font-size:.8rem;color:var(--ink-2);margin-bottom:.5rem">{md_inline(it["context"])}</div>' if it.get("context") else ""
        out.append(f'<div class="variant"><div class="vh"><span class="vl">{esc(it.get("label",""))}</span>'
                   f'<span>{cnt} {verdict} {btn}</span></div>{meta}'
                   f'<div class="vt">{para_html(it.get("text","")) or ""}</div>'
                   + (f'<div class="v-eval md">{md(ev)}</div>' if ev else "") + '</div>')
    return "".join(out)


def r_critique(s):
    out = []
    labels = [("problem", "Problem"), ("why", "Why it matters"), ("alternative", "Alternative"), ("principle", "Principle")]
    for c in s.get("items", []):
        dl = "".join(f"<dt>{l}</dt><dd class='md'>{md(c.get(k))}</dd>" for k, l in labels if c.get(k))
        out.append(f'<div class="crit"><div class="passage">{md_inline(c.get("passage",""))}</div>'
                   f'<button class="btn c-btn">Reveal critique</button><dl>{dl}</dl></div>')
    return "".join(out)


def r_dossier(s):
    ms = "".join(f'<div class="metric"><div class="ml">{esc(str(m["label"]))}</div><div class="mv">{md_inline(str(m["value"]))}</div></div>'
                 for m in s.get("metrics", []))
    return f'<div class="metrics">{ms}</div><div class="md">{md(s.get("body"))}</div>'


def r_table(s):
    cols = "".join(f"<th>{esc(str(c))}</th>" for c in s.get("columns", []))
    rows = "".join("<tr>" + "".join(f"<td>{md_inline(str(v)) if v is not None else ''}</td>" for v in r) + "</tr>"
                   for r in s.get("rows", []))
    cap = f'<div class="caption">{md_inline(s["caption"])}</div>' if s.get("caption") else ""
    return f'<div style="overflow-x:auto"><table class="data"><tr>{cols}</tr>{rows}</table></div>{cap}'


def r_timeline(s):
    items = "".join(f'<div class="tl-item"><div class="tl-when">{esc(str(i.get("when","")))}</div>'
                    f'<div class="tl-title">{md_inline(i.get("title",""))}</div><div class="md">{md(i.get("body"))}</div></div>'
                    for i in s.get("items", []))
    return f'<div class="tl">{items}</div>'


def r_tree_node(n):
    opts = []
    for o in n.get("options", []):
        inner = (f'<div class="dt-leaf md">{md(o["result"])}</div>' if o.get("result") else "")
        if o.get("node"):
            inner += r_tree_node(o["node"])
        opts.append(f'<details class="dt-opt"><summary>{esc(o.get("label",""))}</summary>{inner}</details>')
    return f'<div class="dt-node"><div class="dt-q">{md_inline(n.get("question",""))}</div>{"".join(opts)}</div>'


def r_decision_tree(s):
    return r_tree_node(s["root"])


FIELD_LABELS = {"organization": "Organization", "program": "Program", "link": "Official link", "type": "Type",
                "location": "Location", "eligibility": "Eligibility", "compensation": "Compensation / cost",
                "application": "Application process", "deadline": "Deadline / cycle", "commitment": "Commitment",
                "responsibilities": "Potential responsibilities", "value": "Educational value",
                "accessibility": "Accessibility", "verified": "Verified"}


def slug(v):
    return re.sub(r"[^a-z0-9]+", "-", str(v).lower()).strip("-")


def r_directory(s):
    fields = s.get("fields") or list(FIELD_LABELS)
    ff = s.get("filter_fields", [])
    entries = s.get("entries", [])
    sels = []
    for f in ff:
        vals = sorted({str(e.get(f, "Unknown")) for e in entries})
        opts = "".join(f'<option value="{slug(v)}">{esc(v)}</option>' for v in vals)
        sels.append(f'<select class="df" data-field="{f}"><option value="">All: {esc(FIELD_LABELS.get(f, f))}</option>{opts}</select>')
    tools = (f'<div class="dir-tools"><input class="dq" placeholder="Search programs, eligibility, locations…">'
             f'{"".join(sels)}<span class="dir-count"></span></div>')
    rows = []
    for e in entries:
        data = " ".join(f'data-{f}="{slug(e.get(f, "Unknown"))}"' for f in ff)
        dl = []
        for f in fields:
            if f in ("organization", "program"):
                continue
            v = e.get(f, "Unknown")
            if f == "link" and v and str(v).startswith("http"):
                vv = f'<a href="{esc(v)}" target="_blank" rel="noopener">{esc(v)}</a>'
            else:
                vv = md_inline(str(v))
            dl.append(f"<dt>{esc(FIELD_LABELS.get(f, f))}</dt><dd>{vv}</dd>")
        rows.append(f'<div class="dir-entry" {data}><h3>{esc(str(e.get("program","")))}</h3>'
                    f'<div class="org">{esc(str(e.get("organization","")))}</div><dl>{"".join(dl)}</dl></div>')
    return f'<div class="directory">{tools}{"".join(rows)}</div>'


# ---- charts (server-side SVG; sequential blue ramp; categorical slots in fixed order)
SEQ = ["#eef5fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def fmt(v, kind):
    if v is None:
        return "—"
    if kind == "percent":
        return f"{v:.1f}%" if v < 10 and v != round(v) else f"{v:.0f}%" if v == round(v) else f"{v:.1f}%"
    if isinstance(v, float) and v != int(v):
        return f"{v:,.1f}"
    return f"{int(v):,}"


def heat_color(v, lo, hi):
    if v is None:
        return "#f1f0ec"
    t = 0 if hi == lo else (v - lo) / (hi - lo)
    return SEQ[min(len(SEQ) - 1, int(t * (len(SEQ) - 1) + 0.5))]


def table_view(headers, rows):
    th = "".join(f"<th>{esc(str(h))}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f'<details class="tableview"><summary>Show data table</summary><table class="data"><tr>{th}</tr>{tr}</table></details>'


def r_chart(s):
    kind = s.get("chart")
    vf = s.get("value_format", "number")
    q = f'<div class="chart-q">Question: {md_inline(s["question"])}</div>' if s.get("question") else ""
    svg = ""
    tv = ""
    if kind == "heatmap":
        xs, ys, vals = s["x"], s["y"], s["values"]
        cw, chh, lw, th_ = 74, 34, 96, 70
        W, H = lw + cw * len(xs) + 10, th_ + chh * len(ys) + 40
        flat = [v for r in vals for v in r if v is not None]
        lo, hi = (s.get("min", min(flat)), s.get("max", max(flat))) if flat else (0, 1)
        parts = [f'<svg viewBox="0 0 {W} {H}" width="{W}" role="img" aria-label="{esc(s.get("heading",""))}">']
        parts.append(f'<text x="{lw + cw*len(xs)/2}" y="14" text-anchor="middle" font-size="12" fill="#55555a" font-weight="600">{esc(s.get("x_label",""))}</text>')
        for j, x in enumerate(xs):
            parts.append(f'<text x="{lw + cw*j + cw/2}" y="{th_-12}" text-anchor="end" font-size="10.5" fill="#55555a" transform="rotate(-35 {lw + cw*j + cw/2} {th_-12})">{esc(str(x))}</text>')
        for i, y in enumerate(ys):
            parts.append(f'<text x="{lw-8}" y="{th_ + chh*i + chh/2 + 4}" text-anchor="end" font-size="11" fill="#55555a">{esc(str(y))}</text>')
            for j, x in enumerate(xs):
                v = vals[i][j]
                c = heat_color(v, lo, hi)
                t = 0 if v is None or hi == lo else (v - lo) / (hi - lo)
                ink = "#ffffff" if t > 0.55 else "#1d1d1f"
                tipt = f"{s.get('y_label','')} {y}, {s.get('x_label','')} {x}: {fmt(v, vf)}"
                extra = s.get("tips")
                if extra and extra[i][j]:
                    tipt += " — " + extra[i][j]
                parts.append(f'<g data-tip="{esc(tipt)}"><rect x="{lw + cw*j + 1}" y="{th_ + chh*i + 1}" width="{cw-2}" height="{chh-2}" rx="3" fill="{c}"/>'
                             f'<text x="{lw + cw*j + cw/2}" y="{th_ + chh*i + chh/2 + 4}" text-anchor="middle" font-size="11" fill="{ink}">{fmt(v, vf)}</text></g>')
        parts.append(f'<text x="12" y="{th_ + chh*len(ys)/2}" font-size="12" fill="#55555a" font-weight="600" transform="rotate(-90 12 {th_ + chh*len(ys)/2})" text-anchor="middle">{esc(s.get("y_label",""))}</text>')
        parts.append("</svg>")
        svg = "".join(parts)
        tv = table_view([s.get("y_label", "") + " \\ " + s.get("x_label", "")] + xs,
                        [[y] + [fmt(v, vf) for v in vals[i]] for i, y in enumerate(ys)])
    elif kind in ("bar", "line"):
        cats = s["x"]
        series = s["series"]
        W, H, L, B, T, R = 860, 380, 70, 70, 30, 150
        allv = [v for se in series for v in se["values"] if v is not None]
        hi = s.get("max") or (max(allv) * 1.1 if allv else 1)
        lo = s.get("min", 0)
        pw, ph = W - L - R, H - T - B

        def yv(v):
            return T + ph - (v - lo) / (hi - lo) * ph
        parts = [f'<svg viewBox="0 0 {W} {H}" width="{W}" role="img" aria-label="{esc(s.get("heading",""))}">']
        for k in range(6):
            gv = lo + (hi - lo) * k / 5
            y = yv(gv)
            parts.append(f'<line x1="{L}" x2="{L+pw}" y1="{y}" y2="{y}" stroke="#e3e1dc"/>'
                         f'<text x="{L-8}" y="{y+4}" text-anchor="end" font-size="11" fill="#85858b">{fmt(gv, vf)}</text>')
        n = len(cats)
        step = pw / n
        for j, c in enumerate(cats):
            if n <= 16 or j % max(1, n // 12) == 0:
                parts.append(f'<text x="{L + step*j + step/2}" y="{T+ph+18}" text-anchor="end" font-size="10.5" fill="#55555a" transform="rotate(-30 {L + step*j + step/2} {T+ph+18})">{esc(str(c))}</text>')
        if kind == "bar":
            m = len(series)
            bw = max(4, (step * 0.72) / m - 2)
            for si, se in enumerate(series):
                col = se.get("color") or CAT[si % 8]
                for j, v in enumerate(se["values"]):
                    if v is None:
                        continue
                    x = L + step*j + step*0.14 + si*(bw+2)
                    y = yv(v)
                    parts.append(f'<rect data-tip="{esc(se["name"])} · {esc(str(cats[j]))}: {fmt(v, vf)}" x="{x}" y="{y}" width="{bw}" height="{T+ph-y}" rx="2" fill="{col}"/>')
                    if s.get("label_bars"):
                        parts.append(f'<text x="{x+bw/2}" y="{y-4}" text-anchor="middle" font-size="10" fill="#55555a">{fmt(v, vf)}</text>')
        else:
            for si, se in enumerate(series):
                col = se.get("color") or CAT[si % 8]
                pts = [(L + step*j + step/2, yv(v), v, cats[j]) for j, v in enumerate(se["values"]) if v is not None]
                parts.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" points="{" ".join(f"{x},{y}" for x,y,_,_ in pts)}"/>')
                for x, y, v, c in pts:
                    parts.append(f'<circle data-tip="{esc(se["name"])} · {esc(str(c))}: {fmt(v, vf)}" cx="{x}" cy="{y}" r="4" fill="{col}" stroke="#fff" stroke-width="2"/>')
                if pts:
                    x, y, _, _ = pts[-1]
                    parts.append(f'<text x="{x+10}" y="{y+4}" font-size="11" fill="#1d1d1f">{esc(se["name"])}</text>')
        if len(series) > 1:
            for si, se in enumerate(series):
                col = se.get("color") or CAT[si % 8]
                parts.append(f'<rect x="{L+pw+20}" y="{T + si*20}" width="12" height="12" rx="2" fill="{col}"/>'
                             f'<text x="{L+pw+38}" y="{T + si*20 + 10}" font-size="11" fill="#1d1d1f">{esc(se["name"])}</text>')
        if s.get("y_label"):
            parts.append(f'<text x="14" y="{T+ph/2}" font-size="12" fill="#55555a" font-weight="600" transform="rotate(-90 14 {T+ph/2})" text-anchor="middle">{esc(s["y_label"])}</text>')
        parts.append("</svg>")
        svg = "".join(parts)
        tv = table_view([s.get("x_label", "")] + [se["name"] for se in series],
                        [[c] + [fmt(se["values"][j], vf) for se in series] for j, c in enumerate(cats)])
    annos = s.get("annotations")
    an = ("<ul class='chart-anno'>" + "".join(f"<li>{md_inline(a)}</li>" for a in annos) + "</ul>") if annos else ""
    cap = f'<div class="caption">{md_inline(s["caption"])}</div>' if s.get("caption") else ""
    return f'<div class="chart">{q}<div style="overflow-x:auto">{svg}</div>{tv}{an}{cap}</div>'


def r_html(s):
    return s.get("html", "")


RENDERERS = {"text": r_text, "callout": r_callout, "questions": r_questions, "essay": r_essay,
             "rewrite": r_rewrite, "variants": r_variants, "critique": r_critique, "dossier": r_dossier,
             "table": r_table, "timeline": r_timeline, "decision_tree": r_decision_tree,
             "directory": r_directory, "chart": r_chart, "html": r_html}


def render_section(s, idx):
    t = s.get("type")
    if t not in RENDERERS:
        raise ValueError(f"unknown section type {t!r}")
    inner = RENDERERS[t](s)
    if t == "callout" and not s.get("heading"):
        return inner
    head = f'<h2>{esc(s["heading"])}</h2>' if s.get("heading") else ""
    step = f'<span class="step-tag">{esc(s["step"])}</span>' if s.get("step") else ""
    rev = " revealable" if s.get("reveal") else ""
    g = gate(s) if s.get("reveal") else ""
    return (f'<section class="sec{rev}" id="s{idx}">{step}{head if not s.get("reveal") else ""}{g}'
            f'<div class="sec-body">{head if s.get("reveal") else ""}{inner}</div></section>')


def page(title, body_html, cls=""):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{esc(title)}</title><style>{CSS}</style></head><body class="{cls}">{body_html}'
            f'<script>{JS}</script></body></html>')


def bar(back, extra=""):
    return (f'<div class="bar"><div class="wrap"><a class="crumb" href="{back}">← Library</a>{extra}'
            '<span class="seg"><button data-mode="recording">Recording mode</button><button data-mode="study">Study mode</button></span>'
            '<button id="reveal-all">Reveal all</button><button id="reset-reveals">Reset</button>'
            '<button data-fs="-1">A−</button><button data-fs="1">A+</button></div></div>')


def render_artifact(a):
    secs = "".join(render_section(s, i) for i, s in enumerate(a.get("sections", [])))
    fiction = ""
    own = any(x.get("type") == "callout" and x.get("kind") == "fiction" for x in a.get("sections", []))
    if a.get("fictional") and not own:
        fiction = ('<div class="callout fiction"><span class="lbl">Fictional educational example</span>'
                   'All applicants, essays, patients, letters and outcomes on this page are invented for teaching. '
                   'They are not real people, were not submitted to any school, and must not be copied as anyone’s own experience.</div>')
    src = ""
    if a.get("sources"):
        lis = []
        for sid in a["sources"]:
            s = SOURCES.get(sid)
            if s:
                lis.append(f'<li><a href="{esc(s["url"])}">{esc(s["title"])}</a> — {esc(s["organization"])} '
                           f'(accessed {esc(str(s.get("accessed","")))})</li>')
        src = f'<h3>Sources</h3><ul>{"".join(lis)}</ul>'
    hdr = (f'<header class="art"><div class="kicker">{esc(a["series"])} · {esc(a["id"])}</div>'
           f'<h1>{esc(a["title"])}</h1><p class="summary">{md_inline(a.get("summary",""))}</p></header>')
    foot = (f'<footer class="art">{src}<p>The Free Medical School Admissions Masterclass. Educational material only; '
            'not an official admissions rubric and not a prediction of any individual outcome.</p></footer>')
    body = bar("../dashboard/index.html", f'<a class="btn" href="notes/{a["id"]}.html">Presenter notes</a>') + \
        f'<div class="wrap">{hdr}{fiction}{secs}{foot}</div>'
    return page(f'{a["id"]} · {a["title"]}', body)


def li(items):
    return "<ul>" + "".join(f"<li>{md_inline(i)}</li>" for i in items or []) + "</ul>"


def render_notes(a):
    pn = a.get("presenter_notes", {})
    m = a.get("metadata", {})
    rv = a.get("review") or {}
    meta = [("Artifact ID", a["id"]), ("Series", a["series"]), ("Subseries", a.get("subseries", "")),
            ("Format", a.get("format", "")), ("Stage", ", ".join(a.get("stage", []))),
            ("Status", a.get("status", "")), ("Alternative titles", " / ".join(m.get("alt_titles", []))),
            ("Thumbnail concept", m.get("thumbnail", "")), ("Estimated duration", f'{m.get("duration_min","?")} minutes'),
            ("Audience", m.get("audience", "")), ("Learning objective", m.get("objective", "")),
            ("Related artifacts", ", ".join(m.get("related", []))), ("Applicant fact sheets", ", ".join(a.get("applicants", [])))]
    mg = "".join(f"<dt>{esc(k)}</dt><dd>{md_inline(str(v))}</dd>" for k, v in meta)
    scores = rv.get("scores", {})
    comments = rv.get("comments", {})
    srows = "".join(f'<tr><td>{esc(k.replace("_"," ").title())}</td><td><span class="score{" low" if v < 4 else ""}">{v}</span></td>'
                    f'<td>{md_inline(comments.get(k, ""))}</td></tr>' for k, v in scores.items())
    review = (f'<p><b>Verdict:</b> {esc(str(rv.get("verdict","not reviewed")))} · <b>Reviewer:</b> {esc(str(rv.get("reviewer","—")))} · '
              f'<b>Date:</b> {esc(str(rv.get("date","—")))}</p>'
              + (f'<table class="data"><tr><th>Dimension</th><th>Score</th><th>Comment</th></tr>{srows}</table>' if srows else "")
              + (f'<h3>Issues fixed after review</h3>{li(rv.get("issues_fixed"))}' if rv.get("issues_fixed") else ""))
    srcs = []
    for sid in a.get("sources", []):
        s = SOURCES.get(sid)
        srcs.append(f'<li>{esc(sid)}: ' + (f'<a href="{esc(s["url"])}">{esc(s["title"])}</a> ({esc(s["organization"])}, accessed {esc(str(s.get("accessed","")))}; cycle {esc(str(s.get("cycle","n/a")))})' if s else '<b>MISSING FROM REGISTRY</b>') + '</li>')
    body = (bar("../../dashboard/index.html", f'<a class="btn" href="../{a["id"]}.html">Open artifact</a>')
            + f'<div class="wrap narrow notes"><header class="art"><div class="kicker">Presenter notes · private · {esc(a["id"])}</div>'
            f'<h1>{esc(a["title"])}</h1></header>'
            f'<section class="sec"><h2>Recording guide</h2><h3>Opening hook</h3><p>{md_inline(pn.get("hook",""))}</p>'
            f'<h3>Primary objective</h3><p>{md_inline(pn.get("objective",""))}</p>'
            f'<h3>Discussion points</h3>{li(pn.get("discussion_points"))}'
            f'<h3>Highlight on screen</h3>{li(pn.get("highlight"))}'
            f'<h3>Reveal sequence</h3><ol>{"".join(f"<li>{md_inline(x)}</li>" for x in pn.get("reveal_sequence", []))}</ol>'
            f'<h3>Caveats</h3>{li(pn.get("caveats"))}'
            f'<h3>Key concluding lessons</h3>{li(pn.get("key_lessons"))}</section>'
            f'<section class="sec"><h2>Publishing metadata</h2><dl class="meta-grid">{mg}</dl>'
            f'<h3>YouTube description</h3><div class="md">{md(m.get("youtube_description",""))}</div></section>'
            f'<section class="sec"><h2>Sources and verification</h2><ul>{"".join(srcs) or "<li>No external factual claims.</li>"}</ul></section>'
            f'<section class="sec"><h2>Quality review record</h2>{review}</section></div>')
    return page(f'Notes · {a["id"]}', body)


def all_artifacts():
    out = {}
    for p in sorted(ART.rglob("*.yaml")):
        try:
            a = load_yaml(p)
        except yaml.YAMLError as e:
            print(f"SKIP {p.name}: YAML error: {str(e).splitlines()[0]}", file=sys.stderr)
            continue
        a["_path"] = str(p.relative_to(ROOT))
        out[a["id"]] = a
    return out


def render_dashboard(arts):
    if not (ROOT / "curriculum" / "manifest.yaml").exists() or not (TPL / "dashboard.html").exists():
        return
    manifest = load_yaml(ROOT / "curriculum" / "manifest.yaml")
    rows = []
    for e in manifest["artifacts"]:
        a = arts.get(e["id"])
        row = {"id": e["id"], "series": e["series"], "subseries": e.get("subseries", ""), "title": e["title"],
               "format": e.get("format", ""), "stage": e.get("stage", []), "status": e.get("status", "planned"),
               "topic": e.get("topic", ""), "built": False}
        if a:
            row.update({"title": a["title"], "format": a.get("format", row["format"]), "stage": a.get("stage", row["stage"]),
                        "status": a.get("status", "draft"), "summary": a.get("summary", ""),
                        "duration": a.get("metadata", {}).get("duration_min"),
                        "verdict": (a.get("review") or {}).get("verdict", ""), "built": True})
        rows.append(row)
    tpl = (TPL / "dashboard.html").read_text()
    out = tpl.replace("/*__CSS__*/", CSS).replace("/*__DATA__*/[]", json.dumps(rows, ensure_ascii=False))
    (ROOT / "dashboard" / "index.html").write_text(out)


def main(ids):
    NOTES.mkdir(parents=True, exist_ok=True)
    arts = all_artifacts()
    targets = ids or list(arts)
    for i in targets:
        a = arts[i]
        (EXP / f"{i}.html").write_text(render_artifact(a))
        (NOTES / f"{i}.html").write_text(render_notes(a))
    render_dashboard(arts)
    print(f"rendered {len(targets)} artifact(s)")


if __name__ == "__main__":
    main(sys.argv[1:])
