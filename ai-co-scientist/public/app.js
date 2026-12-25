import { blocksHtml, escapeHtml as e, inlineHtml } from '/markup.js';

const $ = (s, el = document) => el.querySelector(s);
const app = $('#app');
let cfg, project, stream, tab, tabPinned = false, shownVersion = null;

const api = async (path, body, method) => {
  const isForm = body instanceof FormData;
  const res = await fetch(`/api${path}`, body === undefined && !method ? {} : {
    method: method || 'POST', headers: isForm ? {} : { 'content-type': 'application/json' }, body: isForm ? body : JSON.stringify(body || {}),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(data.error || 'The server did not respond. Is it still running?'), { data });
  return data;
};
const toast = (text) => { const t = $('#toast'); t.textContent = text; t.classList.add('show'); clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('show'), 5000); };
const guard = (fn) => async (...a) => { try { return await fn(...a); } catch (err) { toast(err.message); } };

// Only touch the page where something changed, so scrolling, typing and open sections survive updates.
const put = (el, html) => { if (el && el.dataset.html !== hash(html)) { el.innerHTML = html; el.dataset.html = hash(html); return true; } return false; };
const hash = (s) => { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return `${h}.${s.length}`; };

const time = (iso) => new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
const day = (iso) => new Date(iso).toLocaleDateString([], { day: 'numeric', month: 'short', year: 'numeric' });
const list = (xs, tag = 'ul') => (xs.length ? `<${tag}>${xs.map((x) => `<li>${inlineHtml(x)}</li>`).join('')}</${tag}>` : '');
const size = (b) => (b > 1e6 ? `${(b / 1e6).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

// ---------- start page ----------

async function home() {
  project = null;
  document.title = 'AI Co-Scientist';
  put($('#crumb'), ''); put($('#status'), '');
  const projects = await api('/projects');
  const phase = { ideas: 'Choosing an idea', plan: 'Plan to approve', run: 'Research run', manuscript: 'Manuscript ready' };
  app.innerHTML = `<div class="home">
    <h1>What do you want to find out?</h1>
    <p class="lead">Describe a topic or ask a question. You will get study ideas to choose from, then a plan to approve, then a finished manuscript with its numbers and citations checked.</p>
    <form class="ask" id="ask">
      <textarea name="question" aria-label="Your topic or question" placeholder="For example: does time of day affect how well wearables detect atrial fibrillation?" required minlength="3"></textarea>
      <div class="row"><span class="soft small">Please leave out patient details.</span><button class="primary">Find study ideas</button></div>
    </form>
    ${projects.length ? `<section class="projects"><h2>Your projects</h2>${projects.map((p) => `<div class="project">
      <a href="#/p/${p.id}">${e(p.title)}</a><span class="soft small">${p.busy ? e(p.busy.label) : p.needsYou ? 'Needs you' : phase[p.phase]}</span>
      <span class="soft small">${day(p.updatedAt)}</span><button class="quiet small" data-act="delete" data-id="${p.id}" data-title="${e(p.title)}">Delete</button></div>`).join('')}</section>` : ''}
  </div>`;
  $('#ask textarea').focus();
}

// ---------- project page ----------

async function open(id) {
  tabPinned = false; shownVersion = null; project = null;
  app.innerHTML = `<div class="work">
    <section class="talk" aria-label="Conversation"><div class="msgs" id="msgs"></div>
      <form class="say" id="say"><textarea name="text" rows="2" aria-label="Message" required></textarea><button class="primary">Send</button></form></section>
    <section class="pane"><div class="tabs" role="tablist" id="tabs"></div><div class="view" id="view" role="tabpanel"></div></section></div>`;
  await refresh(id);
  stream = new EventSource(`/api/projects/${id}/stream`);
  stream.onmessage = guard(() => refresh(id));
  stream.onopen = guard(() => refresh(id)); // catch up after a reconnect
}

let loading = false, again = false;
async function refresh(id) {
  if (loading) { again = true; return; }
  loading = true;
  try {
    const p = await api(`/projects/${id}`);
    if (!location.hash.endsWith(id)) return;
    const moved = project && project.phase !== p.phase;
    if (moved) tabPinned = false;
    if (project && p.versions.length > project.versions.length) shownVersion = null;
    project = p;
    draw();
  } finally {
    loading = false;
    if (again) { again = false; refresh(id); }
  }
}

const TABS = {
  ideas: ['Ideas', (p) => p.ideas.length || p.phase === 'ideas'],
  plan: ['Plan', (p) => p.plan],
  run: ['Progress', () => true],
  data: ['Data', () => true],
  manuscript: ['Manuscript', (p) => p.versions.length],
  checks: ['Checks', (p) => p.versions.length],
  journals: ['Journals', (p) => p.journals],
};

function draw() {
  const p = project;
  document.title = `${p.title} | AI Co-Scientist`;
  put($('#crumb'), e(p.title));
  put($('#status'), `${p.busy ? `<span class="working"><span class="pulse"></span>${e(p.busy.label)}</span><button data-act="stop">Stop</button>` : ''}`
    + (p.demo ? '' : `<span title="Estimated from token use">$${p.usage.usd.toFixed(2)} of $${p.budget}</span><button class="quiet" data-act="budget">Change cap</button>`));

  if (!tabPinned) tab = p.phase === 'ideas' && !p.ideas.length ? 'run' : p.phase === 'manuscript' && !p.versions.length ? 'run' : p.phase;
  if (!TABS[tab][1](p)) tab = 'run';
  const worst = p.versions.length ? ['fail', 'warn'].find((s) => version().audit.checks.some((c) => c.status === s)) : null;
  put($('#tabs'), Object.entries(TABS).filter(([, t]) => t[1](p)).map(([k, [name]]) =>
    `<button role="tab" aria-selected="${k === tab}" data-act="tab" data-tab="${k}">${name}${k === 'checks' && worst ? `<span class="dot ${worst}" title="Needs attention"></span>` : ''}</button>`).join(''));

  const msgs = $('#msgs');
  const nearEnd = msgs.scrollHeight - msgs.scrollTop - msgs.clientHeight < 80;
  const changed = put(msgs, p.messages.map((m) => `<div class="msg ${m.role === 'user' ? 'user' : ''}">${blocksHtml(m.text)}</div>`).join('')
    + (p.busy ? `<div class="working soft"><span class="pulse"></span>${e(p.busy.label)}</div>` : ''));
  if (changed && nearEnd) msgs.scrollTop = msgs.scrollHeight;
  const box = $('#say textarea');
  box.placeholder = p.busy ? 'You can write again when this step finishes' : { ideas: 'Ask about an idea, or say what to change', plan: 'Ask about the plan, or say what to change', run: 'Ask a question', manuscript: 'Say what to change in the manuscript' }[p.phase];
  $('#say button').disabled = Boolean(p.busy);

  const view = $('#view');
  if (view.dataset.tab !== tab) { view.scrollTop = 0; view.dataset.tab = tab; }
  put(view, notice(p) + views[tab](p));
}

const version = () => project.versions.find((v) => v.number === shownVersion) || project.versions.at(-1);

function notice(p) {
  if (!p.error || p.busy) return '';
  const { kind, message } = p.error;
  return `<div class="notice ${kind === 'failed' ? 'fail' : ''}">${inlineHtml(message)}<div class="row">
    ${kind === 'needs_input' ? '<button class="primary" data-act="upload">Add data</button>' : ''}
    ${kind === 'budget' ? '<button class="primary" data-act="budget">Change cap</button>' : ''}
    ${p.error.retry ? `<button data-act="resume">${kind === 'failed' ? 'Try again' : 'Resume'}</button>` : ''}</div></div>`;
}

const refName = (r) => { const x = project.refs[r]; return x ? `${x.title}${x.year ? ` (${x.year})` : ''}` : r; };
const refLink = (r) => { const x = project.refs[r]; const u = x?.doi ? `https://doi.org/${x.doi}` : x?.pmid ? `https://pubmed.ncbi.nlm.nih.gov/${x.pmid}/` : ''; return u ? `<a href="${e(u)}" target="_blank" rel="noopener noreferrer">${e(refName(r))}</a>` : e(refName(r)); };

const views = {
  ideas: (p) => (!p.ideas.length ? '<p class="empty">Ideas will appear here.</p>' : p.ideas.map((x, i) => `<article class="idea ${p.selectedIdea === i ? 'chosen' : ''}">
      <h3>${e(x.title)}</h3><p>${e(x.question)}</p>
      <p class="soft">${e(x.gap)}</p><p>${e(x.approach)}</p>
      <p class="soft small">${e(cfg.modes[x.mode])}. Data: ${e(x.data_source)}</p>
      ${x.review ? `<p><strong>Main objection:</strong> ${e(x.review.strongest_objection)}</p>${x.review.already_done_by.length ? `<p>Overlaps with ${x.review.already_done_by.map(refLink).join('; ')}</p>` : ''}` : ''}
      ${x.key_refs.length ? `<details class="small"><summary>Builds on ${x.key_refs.length} paper${x.key_refs.length > 1 ? 's' : ''}</summary><ul>${x.key_refs.map((r) => `<li>${refLink(r)}</li>`).join('')}</ul></details>` : ''}
      <div class="foot">${x.review ? `<div class="scores"><span>Novelty <b>${x.review.novelty}/5</b></span><span>Feasibility <b>${x.review.feasibility}/5</b></span><span>Impact <b>${x.review.impact}/5</b></span></div>` : '<span></span>'}
      ${p.phase === 'ideas' || p.phase === 'plan' ? `<button data-act="choose" data-i="${i}" ${p.busy ? 'disabled' : ''}>${p.selectedIdea === i ? 'Plan again from this idea' : 'Plan this study'}</button>` : ''}</div>
    </article>`).join('')),

  plan: ({ plan: q, ...p }) => `<div class="plan-head"><h2>${e(q.title)}</h2><span class="soft small">Version ${q.version}${q.approvedAt ? `<br>Approved ${day(q.approvedAt)}` : ''}</span></div>
    ${q.amendedAfterResults ? '<div class="notice">This plan was changed after results had been seen. The manuscript will say so.</div>' : ''}
    ${q.needs_from_scientist.length ? `<div class="notice"><strong>Needed from you</strong>${list(q.needs_from_scientist)}</div>` : ''}
    <dl class="facts">${[
      ['Question', e(q.question)], ['Hypothesis', e(q.hypothesis)], ['Type of study', e(cfg.modes[q.mode])], ['Design', e(q.design)],
      ['Primary outcome', e(q.primary_outcome)], ['Secondary outcomes', list(q.secondary_outcomes)],
      ['Data', list(q.data_needed.map((d) => `**${d.name}** (${{ fetch: 'the team downloads it', upload: 'you upload it', generate: 'calculated' }[d.how]}). ${d.source}. ${d.notes}`))],
      ['Analysis', list(q.analysis_steps, 'ol')], ['Literature questions', list(q.literature_questions)],
      ['Agents', list(q.agents.map((a) => `**${cfg.agents[a.key].name}:** ${a.task}`))],
      ['Known limits', list(q.limitations)], ['Ethics', e(q.ethics)], ['Reporting guideline', e(q.reporting_guideline)],
    ].filter(([, v]) => v).map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>
    ${p.phase === 'plan' ? `<div class="approve"><span class="soft">Approving locks this plan and starts the research.</span><div class="row">
      ${p.canDiscardPlan ? `<button data-act="discard" ${p.busy ? 'disabled' : ''}>Keep the current manuscript</button>` : ''}
      <button class="primary" data-act="approve" ${p.busy ? 'disabled' : ''}>Approve and start</button></div></div>` : ''}`,

  run: (p) => `${p.phase === 'run' || p.phase === 'manuscript' ? `<section>${p.stages.map((s) => `<div class="stage ${s.status}"><span class="mark">${s.status === 'done' ? '✓' : s.status === 'running' ? '<span class="pulse"></span>' : ''}</span><span>${e(s.label)}</span><span class="soft small">${s.status === 'done' ? `Done ${time(s.finishedAt)}` : s.status === 'running' ? `Since ${time(s.startedAt)}` : ''}</span></div>`).join('')}</section>` : ''}
    <section class="log"><h3>Activity</h3>${p.events.length ? `<ol>${[...p.events].reverse().map((x) => `<li><time>${time(x.at)}</time><b>${e(x.agent)}</b><span>${e(x.text)}</span></li>`).join('')}</ol>` : '<p class="empty">The team is getting started.</p>'}</section>`,

  data: (p) => {
    const mine = p.files.filter((f) => f.origin === 'upload'), got = p.files.filter((f) => f.origin === 'public');
    const row = (f) => `<div class="file"><div><a href="/api/projects/${p.id}/files/${f.id}">${e(f.name)}</a> <span class="soft small">${size(f.bytes)}</span>
      <div class="soft small">${e(f.description)}${f.origin === 'public' ? `<br>From ${e(f.source)}, ${day(f.at)}` : ''}</div></div>
      ${f.origin === 'upload' && !p.busy ? `<button class="quiet small" data-act="remove-file" data-id="${f.id}">Remove</button>` : ''}</div>`;
    return `<div class="tools"><h2>Data</h2><button data-act="upload">Add data</button></div>
      <section>${mine.length ? `<h3>Your files</h3>${mine.map(row).join('')}` : '<p class="soft">You have not added any files. Add one if you want the team to analyse your own dataset.</p>'}</section>
      ${got.length ? `<section class="block"><h3>Downloaded by the team</h3>${got.map(row).join('')}</section>` : ''}`;
  },

  manuscript: (p) => {
    const v = version(), m = v.paper;
    const flag = (html) => html.replace(/\[(AUTHORS:[^\]]*|MISSING [^\]]*)\]/g, '<mark>[$1]</mark>');
    const object = (id) => {
      const label = id.replace(/(\d+)/, ' $1');
      const t = m.tables.find((x) => x.id === id), f = m.figures.find((x) => x.id === id);
      if (t) return `<figure><figcaption><strong>${label}.</strong> ${inlineHtml(t.caption)}</figcaption><div class="scroll"><table><thead><tr>${t.columns.map((c) => `<th>${inlineHtml(c)}</th>`).join('')}</tr></thead><tbody>${t.rows.map((r) => `<tr>${r.map((c) => `<td>${inlineHtml(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div></figure>`;
      if (f) return `<figure><img src="/api/projects/${p.id}/files/${f.file_id}" alt="${e(f.caption)}"><figcaption><strong>${label}.</strong> ${inlineHtml(f.caption)}</figcaption></figure>`;
      return '';
    };
    return `<div class="tools"><div class="row">${p.versions.length > 1 ? p.versions.map((x) => `<button data-act="version" data-n="${x.number}" ${x.number === v.number ? 'disabled' : ''}>Version ${x.number}</button>`).join('') : `<span class="soft">Version ${v.number}, ${day(v.at)}</span>`}</div>
      <div class="row"><a class="btn" href="/api/projects/${p.id}/export/docx?version=${v.number}">Download Word file</a><a class="btn" href="/api/projects/${p.id}/export/ris?version=${v.number}">Download references</a>
      ${p.signoff?.version === v.number ? `<span class="verdict pass">Signed off by ${e(p.signoff.name)}</span>` : v === p.versions.at(-1) ? `<button class="primary" data-act="signoff" ${p.busy ? 'disabled' : ''}>Sign off</button>` : ''}</div></div>
      <article class="sheet"><h1>${e(m.title)}</h1>${m.sections.map((s, i) => `<h2>${e(s.heading)}</h2>${flag(blocksHtml(s.body, object))}${i === 0 && m.keywords.length ? `<p><strong>Keywords:</strong> ${e(m.keywords.join('; '))}</p>` : ''}`).join('')}
      <h2>References</h2><ol class="refs">${m.references.map((r) => `<li>${e(r.text)}${r.url ? ` <a href="${e(r.url)}" target="_blank" rel="noopener noreferrer">Open</a>` : ''}</li>`).join('')}</ol></article>`;
  },

  checks: (p) => {
    const v = version(), word = { pass: 'Passed', warn: 'Look at this', fail: 'Problem' };
    const order = { fail: 0, warn: 1, pass: 2 };
    const say = { accept: 'accept', minor_revision: 'minor revision', major_revision: 'major revision', reject: 'reject' };
    return `<div class="tools"><h2>Checks on version ${v.number}</h2><div class="row">${p.analysis ? `<a class="btn" href="/api/projects/${p.id}/export/code">Download analysis code</a>` : ''}<a class="btn" href="/api/projects/${p.id}/export/record">Download full record</a></div></div>
      <section>${[...v.audit.checks].sort((a, b) => order[a.status] - order[b.status]).map((c) => `<div class="checkrow"><span class="verdict ${c.status}">${word[c.status]}</span><div><h3>${e(c.name)}</h3><p>${e(c.summary)}</p>${list(c.items)}</div></div>`).join('')}</section>
      <section class="block issues"><h3>Reviewer's opinion: ${say[v.recommendation]}</h3><p>${e(v.assessment)}</p>
        ${v.openIssues.map((i) => `<div class="issue"><strong>${i.severity === 'major' ? 'Major' : 'Minor'}, ${e(i.section)}.</strong> ${e(i.problem)}<br><span class="soft">Suggested fix: ${e(i.fix)}${i.needs === 'scientist' ? ' (your decision)' : i.needs === 'analysis' ? ' (needs new analysis)' : ''}</span></div>`).join('')}
        ${v.missingItems.length ? `<div class="issue"><strong>Reporting guideline items not covered</strong>${list(v.missingItems)}</div>` : ''}</section>
      ${p.replication ? `<section class="block"><h3>Results, original and repeated</h3><div class="scroll"><table><thead><tr><th>Result</th><th>Original</th><th>Repeated</th><th></th></tr></thead><tbody>${p.replication.map((r) => `<tr><td>${e(r.label)}</td><td>${r.original}</td><td>${r.repeat ?? ''}</td><td class="verdict ${r.status === 'agrees' ? 'pass' : r.status === 'differs' ? 'fail' : 'warn'}">${{ agrees: 'Agrees', differs: 'Differs', not_repeated: 'Not repeated' }[r.status]}</td></tr>`).join('')}</tbody></table></div></section>` : ''}`;
  },

  journals: ({ journals: j }) => `<h2 style="margin-bottom:14px">Where to submit</h2><section>${j.journals.map((x, i) => `<div class="journal"><h3>${i + 1}. ${e(x.name)}</h3><p>${e(x.fit)}</p><dl>
      <dt>Publisher</dt><dd>${e(x.publisher)}</dd><dt>Article type</dt><dd>${e(x.article_type)}</dd><dt>Main risk</dt><dd>${e(x.risk)}</dd><dt>Limits</dt><dd>${e(x.limits)}</dd><dt>Cost</dt><dd>${e(x.cost)}</dd><dt>AI policy</dt><dd>${e(x.ai_policy)}</dd>
      ${/^https?:\/\//.test(x.url) ? `<dt>Guidelines</dt><dd><a href="${e(x.url)}" target="_blank" rel="noopener noreferrer">${e(x.url)}</a></dd>` : ''}</dl></div>`).join('')}</section>
      <p class="soft small">Confirm limits, charges and AI rules on the journal's own site. You submit the paper yourself.</p>
      <section class="block"><div class="tools"><h3>Cover letter for ${e(j.journals[0].name)}</h3><button data-act="copy-letter">Copy letter</button></div><div class="letter">${e(j.cover_letter)}</div></section>`,
};

// ---------- actions ----------

const actions = {
  tab: (b) => { tab = b.dataset.tab; tabPinned = true; draw(); },
  choose: (b) => api(`/projects/${project.id}/choose`, { index: Number(b.dataset.i) }),
  approve: () => api(`/projects/${project.id}/approve`, {}),
  discard: () => api(`/projects/${project.id}/discard-plan`, {}).then(() => refresh(project.id)),
  stop: () => api(`/projects/${project.id}/stop`, {}),
  resume: () => api(`/projects/${project.id}/resume`, {}),
  version: (b) => { shownVersion = Number(b.dataset.n); draw(); },
  upload: () => { $('#upload-form').reset(); $('#upload-warning').hidden = true; $('#upload').showModal(); },
  'remove-file': (b) => (confirm('Remove this file from the project?') ? api(`/projects/${project.id}/files/${b.dataset.id}`, undefined, 'DELETE') : null),
  signoff: () => {
    const open = version().audit.checks.filter((c) => c.status !== 'pass');
    $('#signoff-form').reset();
    $('#signoff-open').innerHTML = open.length ? `<div class="notice" style="margin:0">${open.length} of ${version().audit.checks.length} checks still open (${e(open.map((c) => c.name).join('; '))}). This is recorded with your sign-off.</div>` : '';
    $('#signoff').showModal();
  },
  'close-dialog': (b) => b.closest('dialog').close(),
  'copy-letter': async () => { await navigator.clipboard.writeText(project.journals.cover_letter); toast('Letter copied'); },
  budget: async () => {
    const x = prompt('Spending cap for this project, in US dollars:', project.budget);
    if (x === null) return;
    if (!(Number(x) >= 1 && Number(x) <= 1000)) throw new Error('Enter an amount from 1 to 1000.');
    await api(`/projects/${project.id}/budget`, { budget: Number(x) });
  },
  delete: async (b) => {
    if (!confirm(`Delete "${b.dataset.title}" and all its files? This cannot be undone.`)) return;
    await api(`/projects/${b.dataset.id}`, undefined, 'DELETE');
    await home();
  },
};
document.addEventListener('click', guard(async (ev) => {
  const b = ev.target.closest('[data-act]');
  if (!b || b.disabled) return;
  await actions[b.dataset.act](b);
}));

const forms = {
  ask: async (f) => { const { id } = await api('/projects', { question: f.question.value }); location.hash = `#/p/${id}`; },
  say: async (f) => { const text = f.text.value.trim(); if (!text || project.busy) return; await api(`/projects/${project.id}/messages`, { text }); f.reset(); $('#msgs').scrollTop = 1e9; },
  'upload-form': async (f) => {
    const warn = $('#upload-warning'), data = new FormData(f), b = $('[type=submit]', f);
    if (!warn.hidden) data.set('override', 'yes');
    b.disabled = true;
    try {
      await api(`/projects/${project.id}/files`, data);
      $('#upload').close();
      toast('File added');
    } catch (err) {
      const found = err.data?.screen?.found;
      if (!found?.length) throw err;
      warn.hidden = false;
      warn.textContent = `${err.message} Remove them and choose the file again. If this is a false alarm, press Upload file once more.`;
    } finally { b.disabled = false; }
  },
  'signoff-form': async (f) => { await api(`/projects/${project.id}/signoff`, { name: f.elements.name.value, confirmed: true }); $('#signoff').close(); await refresh(project.id); },
};
document.addEventListener('submit', guard(async (ev) => { ev.preventDefault(); await forms[ev.target.id]?.(ev.target); }));
document.addEventListener('change', (ev) => { if (ev.target.matches('#upload-form [type=file]')) $('#upload-warning').hidden = true; });
document.addEventListener('keydown', (ev) => {
  if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing && ev.target.matches('#say textarea, #ask textarea')) { ev.preventDefault(); ev.target.form.requestSubmit(); }
});

const route = guard(async () => {
  stream?.close(); stream = null;
  const id = location.hash.match(/^#\/p\/([a-z0-9]+)$/)?.[1];
  try { await (id ? open(id) : home()); } catch (err) { if (id) location.hash = '#/'; throw err; }
});
addEventListener('hashchange', route);
cfg = await api('/config');
$('#demo').hidden = !cfg.demo;
route();
