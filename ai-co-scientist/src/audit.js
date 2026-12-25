// Checks that do not rely on a model's opinion: are the numbers real, are the citations real,
// did an independent recomputation agree, was the plan followed.
import { verifyReference } from './sources.js';

const NUM = /(?<![\w.])[-\u2212]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?/g;
const toNum = (s) => Number(s.replace(/,/g, '').replace('\u2212', '-'));
const decimals = (s) => (s.split(/[eE]/)[0].split('.')[1] || '').length;

export function numbersIn(text) {
  return [...String(text).matchAll(NUM)].map((m) => ({ raw: m[0], value: toNum(m[0]), decimals: decimals(m[0]) })).filter((n) => Number.isFinite(n.value));
}

/** True if `n` equals some printed number at n's own precision, allowing a proportion shown as a percentage. */
export function isPrinted(n, printed) {
  const half = 0.5 * 10 ** -n.decimals * (1 + 1e-9);
  return printed.some((p) => {
    for (const v of [p, p * 100, Math.abs(p), Math.abs(p) * 100]) if (Math.abs(v - n.value) <= half + Math.abs(v) * 1e-12) return true;
    return false;
  });
}

const CONVENTIONS = /\b(?:95|90|99)(?:\.\d)?\s*%\s*(?:CI|CrI|confidence|credible|PI|prediction)|\bp?\s*[<>]\s*0?\.\d+/gi;

/** Reported numbers that never appeared in the analysis output. */
export function untracedNumbers(analysis, stdout) {
  const printed = numbersIn(stdout).map((n) => n.value);
  const bad = [];
  const check = (text, where) => {
    for (const n of numbersIn(text.replace(CONVENTIONS, ' '))) if (!isPrinted(n, printed)) bad.push(`${where}: ${n.raw}`);
  };
  for (const f of analysis.findings) {
    for (const v of f.values) {
      if (!isPrinted({ value: v.value, decimals: Math.min(decimals(String(v.value)), 12) }, printed)) bad.push(`${f.id}.${v.key} value: ${v.value}`);
      check(v.display, `${f.id}.${v.key} display`);
    }
  }
  // Table cells only: captions and headers name parameters. First column is the row label.
  for (const t of analysis.tables) t.rows.forEach((r, i) => r.slice(1).forEach((c) => check(c, `${t.id} row ${i + 1}`)));
  return bad;
}

/** Problems an analysis must fix before it is accepted. */
export function analysisProblems(analysis, stdout) {
  const problems = untracedNumbers(analysis, stdout).slice(0, 15).map((b) => `Not in your printed output: ${b}. Print it, or correct it.`);
  const ids = analysis.findings.map((f) => f.id);
  if (new Set(ids).size !== ids.length) problems.push('Finding ids must be unique.');
  for (const t of analysis.tables) if (t.rows.some((r) => r.length !== t.columns.length)) problems.push(`${t.id}: every row needs ${t.columns.length} cells.`);
  return problems;
}

export const allText = (m) => m.sections.map((s) => s.body).join('\n\n');
export const citedRefs = (m) => {
  const order = [];
  for (const g of allText(m).matchAll(/\[(@R\d+(?:\s*[,;]\s*@R\d+)*)\]/g)) for (const r of g[1].match(/R\d+/g)) if (!order.includes(r)) order.push(r);
  return order;
};

export function manuscriptProblems(m, project, analysis) {
  const problems = [];
  const text = allText(m);
  for (const r of citedRefs(m)) {
    if (!project.library[r]) problems.push(`[@${r}] is not in the library.`);
    else if (project.library[r].retracted) problems.push(`[@${r}] has been retracted. Remove it, or discuss it as retracted in words without citing it as evidence.`);
  }
  if (/@R\d+/.test(text.replace(/\[@R\d+(?:\s*[,;]\s*@R\d+)*\]/g, ''))) problems.push('Some citations are not in the [@R1] or [@R1,@R2] form.');
  const values = valueMap(analysis);
  for (const [, key] of text.matchAll(/\{\{([^}]*)\}\}/g)) if (!values.has(key.trim())) problems.push(`{{${key}}} does not match any verified result.`);
  const objects = new Set([...(analysis?.tables || []), ...(analysis?.figures || [])].map((o) => o.id));
  for (const [, id] of text.matchAll(/\[\[([^\]]*)\]\]/g)) if (!objects.has(id)) problems.push(`[[${id}]] does not exist.`);
  const strays = typedResults(m, analysis, project.plan);
  if (strays.length) problems.push(`These numbers were typed by hand and are not in the plan; use result placeholders: ${strays.slice(0, 10).join(', ')}.`);
  return [...new Set(problems)];
}

const valueMap = (analysis) => new Map((analysis?.findings || []).flatMap((f) => f.values.map((v) => [`${f.id}.${v.key}`, v.display])));

/** Decimals in the Abstract or Results that were typed rather than placed, ignoring study parameters named in the plan. */
export function typedResults(m, analysis, plan) {
  if (!analysis) return [];
  const planned = new Set(numbersIn(JSON.stringify(plan || {})).map((n) => n.value));
  return m.sections.filter((s) => /^(abstract|results)/i.test(s.heading)).flatMap((s) =>
    numbersIn(s.body.replace(/\{\{[^}]*\}\}/g, ' ').replace(/\[\[?[^\]]*\]\]?/g, ' ').replace(CONVENTIONS, ' '))
      .filter((n) => n.decimals > 0 && !planned.has(n.value)).map((n) => n.raw));
}

/** Fills in placeholders, numbers citations in order of appearance. */
export function renderManuscript(m, project, analysis) {
  const values = valueMap(analysis);
  const order = citedRefs(m).filter((r) => project.library[r]);
  const sections = m.sections.map((s) => ({
    heading: s.heading,
    body: s.body
      .replace(/\{\{([^}]*)\}\}/g, (_, k) => values.get(k.trim()) ?? `[MISSING RESULT ${k.trim()}]`)
      .replace(/\[(@R\d+(?:\s*[,;]\s*@R\d+)*)\]/g, (_, g) => {
        const ns = g.match(/R\d+/g).map((r) => order.indexOf(r) + 1);
        return ns.includes(0) ? '[MISSING REFERENCE]' : `[${compress(ns)}]`;
      }),
  }));
  return { title: m.title, keywords: m.keywords, sections, references: order.map((r) => ({ ref: r, text: vancouver(project.library[r]), url: refUrl(project.library[r]) })) };
}

function compress(ns) {
  const s = [...new Set(ns)].sort((a, b) => a - b);
  const out = [];
  for (let i = 0; i < s.length; i++) {
    let j = i;
    while (s[j + 1] === s[j] + 1) j++;
    out.push(j - i >= 2 ? `${s[i]}-${s[j]}` : s.slice(i, j + 1).join(','));
    i = j;
  }
  return out.join(',');
}

export function vancouver(r) {
  const names = r.authors.length > 6 ? `${r.authors.slice(0, 6).join(', ')}, et al` : r.authors.join(', ');
  const where = `${r.year || 'n.d.'}${r.volume ? `;${r.volume}${r.issue ? `(${r.issue})` : ''}` : ''}${r.pages ? `:${r.pages}` : ''}`;
  return [names, r.title, r.journal || (r.preprint ? 'Preprint' : ''), where].filter(Boolean).map((x) => x.replace(/\.$/, '')).join('. ') + '.'
    + (r.preprint ? ' Preprint.' : '') + (r.doi ? ` doi:${r.doi}` : r.pmid ? ` PMID:${r.pmid}` : '');
}
export const refUrl = (r) => (r.doi ? `https://doi.org/${r.doi}` : r.pmid ? `https://pubmed.ncbi.nlm.nih.gov/${r.pmid}/` : null);

/** Relative gap of 1% or a rounding-level difference counts as agreement. */
export function compareReplication(analysis, replication) {
  const got = new Map(replication.values.map((v) => [`${v.finding}.${v.key}`, v]));
  return analysis.findings.flatMap((f) => f.values.map((v) => {
    const r = got.get(`${f.id}.${v.key}`);
    if (!r || r.value === null) return { id: `${f.id}.${v.key}`, label: v.label, original: v.value, repeat: null, status: 'not_repeated', note: r?.note || 'Not recomputed' };
    const gap = Math.abs(r.value - v.value);
    const agree = gap <= Math.max(Math.abs(v.value) * 0.01, 0.5 * 10 ** -Math.min(decimals(String(v.value)), 6));
    return { id: `${f.id}.${v.key}`, label: v.label, original: v.value, repeat: r.value, status: agree ? 'agrees' : 'differs', note: r.note };
  }));
}

export async function auditManuscript({ manuscript, project, analysis, stdout, replication, review, signal }) {
  const checks = [];
  const add = (name, status, summary, items = []) => checks.push({ name, status, summary, items });

  const refs = [];
  for (const id of citedRefs(manuscript)) {
    const r = project.library[id];
    if (!r) { refs.push({ id, status: 'missing', note: 'Not in the library.' }); continue; }
    try {
      refs.push({ id, title: r.title, ...(await verifyReference(r, signal)) });
    } catch (err) {
      if (signal?.aborted) throw err;
      refs.push({ id, title: r.title, status: 'unverified', retracted: r.retracted, note: `Could not be checked: ${err.message}` });
    }
  }
  const retracted = refs.filter((r) => r.retracted), wrong = refs.filter((r) => ['mismatch', 'missing'].includes(r.status)), unsure = refs.filter((r) => r.status === 'unverified');
  add('References exist', retracted.length || wrong.length ? 'fail' : unsure.length || !refs.length ? 'warn' : 'pass',
    refs.length ? `${refs.length - wrong.length - unsure.length} of ${refs.length} confirmed against an outside index${retracted.length ? `; ${retracted.length} retracted` : ''}.` : 'The manuscript cites nothing.',
    [...retracted.map((r) => `RETRACTED: ${r.title}`), ...wrong.map((r) => `${r.title || r.id}: ${r.note}`), ...unsure.map((r) => `${r.title}: ${r.note}`)]);

  const claims = (review?.claims || []).filter((c) => refs.some((r) => r.id === c.ref));
  const unread = refs.filter((r) => !claims.some((c) => c.ref === r.id));
  const bad = claims.filter((c) => c.verdict === 'not_supported'), soft = claims.filter((c) => ['partly', 'cannot_tell'].includes(c.verdict));
  add('Citations support the text', bad.length ? 'fail' : soft.length || unread.length || !review ? 'warn' : 'pass',
    `${claims.length - bad.length - soft.length} of ${refs.length} judged fully supported by the Review agent. This is a model's judgement; read the sources you rely on.`,
    [...bad.map((c) => `Not supported: "${c.claim}" (${project.library[c.ref].title}). ${c.reason}`), ...soft.map((c) => `${c.verdict === 'partly' ? 'Partly supported' : 'Could not tell'}: "${c.claim}" (${project.library[c.ref].title}). ${c.reason}`), ...unread.map((r) => `Not reviewed: ${r.title || r.id}`)]);

  if (analysis) {
    const loose = untracedNumbers(analysis, stdout), typed = typedResults(manuscript, analysis, project.plan);
    const total = analysis.findings.reduce((n, f) => n + f.values.length, 0);
    add('Numbers come from code', loose.length ? 'fail' : typed.length ? 'warn' : 'pass',
      loose.length ? `${loose.length} reported numbers were not found in the analysis output.` : `All ${total} reported results were found in the analysis output.`,
      [...loose, ...typed.map((t) => `Typed by hand: ${t}`)]);

    const rows = replication ? compareReplication(analysis, replication) : [];
    const differs = rows.filter((r) => r.status === 'differs'), skipped = rows.filter((r) => r.status === 'not_repeated');
    add('Results replicate', differs.length ? 'fail' : skipped.length || !rows.length || replication.concerns.length ? 'warn' : 'pass',
      rows.length ? `A second analyst, working blind, matched ${rows.length - differs.length - skipped.length} of ${rows.length} values.` : 'No independent recomputation was run.',
      [...differs.map((r) => `${r.id} (${r.label}): ${r.original} originally, ${r.repeat} on repeat. ${r.note}`), ...skipped.map((r) => `${r.id} (${r.label}): ${r.note}`), ...(replication?.concerns || []).map((c) => `Method concern: ${c}`)]);

    const dev = [...analysis.deviations];
    if (project.plan.amendedAfterResults) dev.unshift('The plan was changed after results had been seen.');
    add('Plan was followed', dev.length ? 'warn' : 'pass', dev.length ? `${dev.length} departure${dev.length > 1 ? 's' : ''} from the plan, to be disclosed.` : 'No departures from the approved plan were reported.', dev);
  }

  const todo = [...allText(manuscript).matchAll(/\[AUTHORS:[^\]]*\]/g)].map((m) => m[0]);
  const problems = manuscriptProblems(manuscript, project, analysis);
  add('Text is complete', problems.length ? 'fail' : todo.length ? 'warn' : 'pass',
    problems.length ? 'Some placeholders or citations are broken.' : todo.length ? `${todo.length} item${todo.length > 1 ? 's' : ''} only you can fill in.` : 'No gaps left in the text.', [...problems, ...todo]);
  return { checks, references: refs };
}
