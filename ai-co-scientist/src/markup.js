// The small markdown subset manuscripts use, parsed once and shared by the browser view and the
// Word export. Everything is escaped, so model output can never inject HTML.
export function parseBlocks(md) {
  const blocks = [];
  let para = [];
  const flush = () => { if (para.length) blocks.push({ type: 'p', text: para.join(' ') }); para = []; };
  for (const raw of (md || '').split('\n')) {
    const line = raw.trim();
    let m;
    if (!line) flush();
    else if ((m = line.match(/^#{1,6}\s+(.*)/))) { flush(); blocks.push({ type: 'h', text: m[1] }); }
    else if ((m = line.match(/^\[\[((?:Table|Figure)\d+)\]\]\.?$/))) { flush(); blocks.push({ type: 'object', id: m[1] }); }
    else if ((m = line.match(/^(?:[-*•])\s+(.*)/))) { flush(); blocks.push({ type: 'li', text: m[1], ordered: false }); }
    else if ((m = line.match(/^\d+[.)]\s+(.*)/))) { flush(); blocks.push({ type: 'li', text: m[1], ordered: true }); }
    else para.push(line);
  }
  flush();
  return blocks;
}

/** Splits text into runs: { text, bold, italic }. */
export function parseInline(text) {
  const runs = [];
  const re = /\*\*(.+?)\*\*|\*(?=\S)(.+?)(?<=\S)\*/g;
  let at = 0;
  for (const m of text.matchAll(re)) {
    if (m.index > at) runs.push({ text: text.slice(at, m.index) });
    runs.push(m[1] !== undefined ? { text: m[1], bold: true } : { text: m[2], italic: true });
    at = m.index + m[0].length;
  }
  if (at < text.length) runs.push({ text: text.slice(at) });
  return runs;
}

export const escapeHtml = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

export const inlineHtml = (text) => parseInline(text).map((r) => {
  const t = escapeHtml(r.text);
  return r.bold ? `<strong>${t}</strong>` : r.italic ? `<em>${t}</em>` : t;
}).join('');

export function blocksHtml(md, renderObject = (_id) => '') {
  let out = '', list = '';
  const close = () => { if (list) out += `</${list}>`; list = ''; };
  for (const b of parseBlocks(md)) {
    if (b.type === 'li') {
      const kind = b.ordered ? 'ol' : 'ul';
      if (list !== kind) { close(); out += `<${kind}>`; list = kind; }
      out += `<li>${inlineHtml(b.text)}</li>`;
      continue;
    }
    close();
    if (b.type === 'h') out += `<h4>${inlineHtml(b.text)}</h4>`;
    else if (b.type === 'object') out += renderObject(b.id);
    else out += `<p>${inlineHtml(b.text)}</p>`;
  }
  close();
  return out;
}
