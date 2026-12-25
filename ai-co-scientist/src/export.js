// Turns a manuscript version into files the scientist can submit or archive.
import fs from 'node:fs';
import { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType, ImageRun, AlignmentType, BorderStyle, Header, Footer, PageNumber, LineNumberRestartFormat, LineRuleType } from 'docx';
import { parseBlocks, parseInline } from './markup.js';
import { renderManuscript } from './audit.js';
import { config } from './config.js';
import { compareReplication } from './audit.js';

export function disclosure(p) {
  const steps = p.stages.analysis
    ? 'search the literature, obtain data, write and run the analysis code, draft the text and suggest journals'
    : 'search the literature, draft the text and suggest journals';
  return `The authors used AI Co-Scientist, a multi-agent system${p.demo ? ' running in demonstration mode with scripted output' : ` built on the Claude model family (${config.model}, Anthropic)`}, to ${steps}. `
    + `The authors chose the question and approved the study plan (version ${p.plan.version}, ${p.plan.approvedAt?.slice(0, 10)}, SHA-256 ${p.plan.hash?.slice(0, 16)}) before the analysis ran${p.plan.amendedAfterResults ? '; that version was amended after earlier results had been seen' : ''}. `
    + (p.signoff ? 'The authors reviewed and edited the content and take full responsibility for it.' : '[AUTHORS: confirm that you have reviewed and edited the content and take full responsibility for it.]');
}

export function dataStatement(p) {
  const files = p.files.filter((f) => f.origin === 'public');
  if (p.plan.mode === 'protocol') return 'No data have been collected for this protocol.';
  if (p.plan.mode === 'simulation' && !files.length) return 'This study used no participant data. The analysis code is supplied with the submission.';
  const pub = files.map((f) => `${f.description || f.name}: ${f.source} (SHA-256 ${f.sha256.slice(0, 16)})`).join('; ');
  const own = p.files.some((f) => f.origin === 'upload') ? '[AUTHORS: say whether and how the uploaded dataset can be shared.]' : '';
  return [pub && `Public data were obtained from: ${pub}.`, own, 'The analysis code is supplied with the submission.'].filter(Boolean).join(' ');
}

/** The complete paper: the agent's sections plus the statements the platform writes from its own records. */
export function fullPaper(p, version) {
  const analysis = p.stages.analysis?.output;
  const r = renderManuscript(version.manuscript, p, analysis);
  return {
    ...r, tables: analysis?.tables || [], figures: analysis?.figures || [],
    sections: [...r.sections, { heading: 'Data and code availability', body: dataStatement(p) }, { heading: 'Use of artificial intelligence', body: disclosure(p) }],
  };
}

const runs = (text, extra = {}) => parseInline(text).map((r) => new TextRun({ text: r.text, bold: r.bold, italics: r.italic, ...extra }));

function pngSize(b) { return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; }

export async function toDocx(store, p, version) {
  const paper = fullPaper(p, version);
  const body = [];
  const object = (id) => {
    const t = paper.tables.find((x) => x.id === id);
    const name = id.replace(/(\d+)/, ' $1');
    if (t) {
      body.push(new Paragraph({ spacing: { before: 240, after: 80 }, keepNext: true, children: [new TextRun({ text: `${name}. `, bold: true }), ...runs(t.caption)] }));
      const line = { style: BorderStyle.SINGLE, size: 6, color: '444444' }, none = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
      const row = (cells, head, last) => new TableRow({ tableHeader: head, cantSplit: true, children: cells.map((c) => new TableCell({
        borders: { top: head ? line : none, bottom: head || last ? line : none, left: none, right: none },
        margins: { top: 50, bottom: 50, left: 80, right: 80 },
        children: [new Paragraph({ spacing: { line: 240, lineRule: LineRuleType.AUTO }, keepNext: !last, children: runs(c, { size: 20, ...(head ? { bold: true } : {}) }) })],
      })) });
      body.push(new Table({ width: { size: 100, type: WidthType.PERCENTAGE }, rows: [row(t.columns, true, false), ...t.rows.map((r, i) => row(r, false, i === t.rows.length - 1))] }));
      body.push(new Paragraph({ text: '' }));
      return;
    }
    const f = paper.figures.find((x) => x.id === id);
    const file = f && p.files.find((x) => x.id === f.file_id);
    if (!file) return;
    const data = fs.readFileSync(store.filePath(p, file));
    const { w, h } = pngSize(data);
    const scale = Math.min(600 / w, 640 / h);
    body.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 240 }, children: [new ImageRun({ type: 'png', data, transformation: { width: Math.round(w * scale), height: Math.round(h * scale) }, altText: { name, title: name, description: f.caption } })] }));
    body.push(new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: `${name}. `, bold: true }), ...runs(f.caption)] }));
  };

  body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun(paper.title)] }));
  body.push(new Paragraph({ children: [new TextRun('[AUTHORS: names, affiliations, corresponding author]')] }));
  for (const s of paper.sections) {
    body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(s.heading)] }));
    for (const b of parseBlocks(s.body)) {
      if (b.type === 'object') object(b.id);
      else if (b.type === 'h') body.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(b.text) }));
      else if (b.type === 'li') body.push(new Paragraph({ bullet: { level: 0 }, children: runs(b.text) }));
      else body.push(new Paragraph({ spacing: { after: 160 }, children: runs(b.text) }));
    }
    if (/^abstract/i.test(s.heading)) body.push(new Paragraph({ children: [new TextRun({ text: 'Keywords: ', bold: true }), new TextRun(paper.keywords.join('; '))] }));
  }
  body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('References')] }));
  paper.references.forEach((r, i) => body.push(new Paragraph({ indent: { left: 480, hanging: 480 }, spacing: { line: 276, lineRule: LineRuleType.AUTO, after: 80 }, children: [new TextRun(`${i + 1}.  ${r.text}`)] })));

  const font = 'Times New Roman';
  const heading = (size, before) => ({ run: { font, size, bold: true, color: '000000' }, paragraph: { spacing: { before, after: 120 }, keepNext: true } });
  const doc = new Document({
    title: paper.title, creator: 'AI Co-Scientist',
    styles: { default: { document: { run: { font, size: 24 }, paragraph: { spacing: { line: 360, lineRule: LineRuleType.AUTO } } }, title: heading(32, 0), heading1: heading(28, 360), heading2: heading(24, 240) } },
    sections: [{
      properties: { lineNumbers: { countBy: 1, restart: LineNumberRestartFormat.CONTINUOUS } },
      headers: p.signoff && !p.demo ? {} : { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: p.demo ? 'Demonstration output. Not for submission.' : `Draft version ${version.number}, not yet verified by the authors`, size: 18, color: '8A1C1C' })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
      children: body,
    }],
  });
  return Packer.toBuffer(doc);
}

/** RIS works in Zotero, EndNote and Mendeley. */
export function toRis(p, version) {
  return fullPaper(p, version).references.map(({ ref }) => {
    const r = p.library[ref];
    return [['TY', r.preprint ? 'UNPB' : 'JOUR'], ...r.authors.map((a) => ['AU', a]), ['TI', r.title], ['JO', r.journal], ['PY', r.year], ['VL', r.volume], ['IS', r.issue], ['SP', r.pages], ['DO', r.doi], ['AN', r.pmid], ['ER', '']]
      .filter(([k, v]) => v || k === 'ER').map(([k, v]) => `${k}  - ${v}`).join('\n');
  }).join('\n\n');
}

export function toCode(p) {
  const part = (title, stage) => (stage?.code || []).map((c, i) => `# ${'='.repeat(70)}\n# ${title}, step ${i + 1}${c.ok ? '' : ' (raised an error)'}\n# ${'='.repeat(70)}\n${c.code}\n${c.stdout ? `\n# --- printed output ---\n${c.stdout.split('\n').map((l) => `# ${l}`).join('\n')}\n` : ''}`).join('\n');
  return `# ${p.plan.title}\n# Every command the agents ran, in order, with what it printed.\n\n${part('Analysis', p.stages.analysis)}\n${part('Replication', p.stages.replication)}`;
}

/** The record behind the paper: plans, approvals, data fingerprints, checks. */
export function provenance(p) {
  return {
    generated_at: new Date().toISOString(), project: p.id, demonstration: p.demo, model: p.demo ? 'scripted' : config.model, question: p.question,
    plans: [...p.planHistory, p.plan].filter(Boolean),
    data: p.files.map(({ stored, ...f }) => f),
    results: p.stages.analysis?.output || null,
    replication: p.stages.replication ? compareReplication(p.stages.analysis.output, p.stages.replication.output) : null,
    versions: p.versions, signoff: p.signoff, usage: p.usage, activity: p.events, conversation: p.messages,
  };
}
