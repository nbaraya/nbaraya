import path from 'node:path';
import express from 'express';
import multer from 'multer';
import { z } from 'zod';
import { config, ROOT } from './src/config.js';
import { Store, now } from './src/store.js';
import { Pipeline, stagesFor, canDiscard } from './src/pipeline.js';
import { makeClient } from './src/llm.js';
import { AGENTS } from './src/agents.js';
import { STUDY_MODES } from './src/schemas.js';
import { screenForIdentifiers } from './src/sources.js';
import { compareReplication } from './src/audit.js';
import { fullPaper, toDocx, toRis, toCode, provenance } from './src/export.js';

const fail = (status, message, extra) => Object.assign(new Error(message), { status, extra });

export function createApp({ store, pipeline, demo = config.demo }) {
  const app = express();
  app.disable('x-powered-by');
  // The app has no accounts, so a page on another site must not be able to drive it.
  app.use((req, res, next) => {
    res.set({
      'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
      'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer',
    });
    const local = ['127.0.0.1', 'localhost', '::1'].includes(config.host);
    const hostname = (req.headers.host || '').replace(/:\d+$/, '').replace(/^\[|\]$/g, '');
    if (local && !['127.0.0.1', 'localhost', '::1'].includes(hostname)) return next(fail(403, 'Unexpected host.'));
    const origin = req.headers.origin;
    if (!['GET', 'HEAD'].includes(req.method) && origin && new URL(origin).host !== req.headers.host) return next(fail(403, 'Cross-site request refused.'));
    next();
  });
  app.use(express.json({ limit: '200kb' }));
  app.use(express.static(path.join(ROOT, 'public')));
  app.get('/markup.js', (_req, res) => res.sendFile(path.join(ROOT, 'src/markup.js')));

  const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: config.maxDatasetBytes, files: 1 } });
  const body = (schema, req) => {
    const r = schema.safeParse(req.body || {});
    if (!r.success) throw fail(400, z.prettifyError(r.error));
    return r.data;
  };
  app.param('id', (req, res, next, id) => {
    res.locals.p = store.get(id);
    next(res.locals.p ? undefined : fail(404, 'Project not found.'));
  });
  const idle = (p) => { if (p.busy) throw fail(409, 'The team is working. Wait for it to finish, or stop it first.'); };
  const current = (p, n = undefined) => {
    const v = n ? p.versions.find((x) => x.number === Number(n)) : p.versions.at(-1);
    if (!v) throw fail(404, 'There is no manuscript yet.');
    return v;
  };

  app.get('/api/config', (_req, res) => res.json({
    demo, model: config.model, budget: config.defaultBudget, modes: STUDY_MODES,
    agents: Object.fromEntries(Object.entries(AGENTS).map(([k, a]) => [k, { name: a.name, blurb: a.blurb }])),
  }));
  app.get('/api/projects', (_req, res) => res.json(store.list().map(({ id, title, phase, busy, updatedAt, demo: d, usage, error }) => ({ id, title, phase, busy, updatedAt, demo: d, usd: usage.usd, needsYou: Boolean(error) }))));

  app.post('/api/projects', (req, res) => {
    const { question } = body(z.object({ question: z.string().trim().min(3, 'Write a topic or a question first.').max(8000) }), req);
    const p = store.create({ question, budget: config.defaultBudget, demo });
    p.messages.push({ role: 'user', text: question, at: now() });
    pipeline.start(p, { type: 'explore' });
    res.status(201).json({ id: p.id });
  });
  app.get('/api/projects/:id', (_req, res) => res.json(view(res.locals.p)));
  app.delete('/api/projects/:id', (_req, res) => { idle(res.locals.p); store.delete(res.locals.p.id); res.json({ ok: true }); });

  app.get('/api/projects/:id/stream', (req, res) => {
    res.set({ 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache', Connection: 'keep-alive' });
    res.flushHeaders();
    let timer = null;
    const send = () => { timer ??= setTimeout(() => { timer = null; res.write('data: changed\n\n'); }, 150); };
    const beat = setInterval(() => res.write(': keep-alive\n\n'), 20_000);
    store.on(res.locals.p.id, send);
    req.on('close', () => { clearInterval(beat); clearTimeout(timer); store.off(res.locals.p.id, send); });
  });

  app.post('/api/projects/:id/messages', (req, res) => {
    const { p } = res.locals;
    const { text } = body(z.object({ text: z.string().trim().min(1).max(20000) }), req);
    idle(p);
    p.messages.push({ role: 'user', text, at: now() });
    pipeline.start(p, { type: 'chat', text });
    res.status(202).json({ ok: true });
  });
  app.post('/api/projects/:id/choose', (req, res) => {
    const { p } = res.locals;
    const { index } = body(z.object({ index: z.number().int().min(0) }), req);
    idle(p);
    if (!p.ideas[index]) throw fail(400, 'That idea is no longer listed.');
    p.messages.push({ role: 'user', text: `Let's go with "${p.ideas[index].title}".`, at: now() });
    pipeline.start(p, { type: 'draft_plan', idea: index, instructions: '' });
    res.status(202).json({ ok: true });
  });
  app.post('/api/projects/:id/approve', (_req, res) => { idle(res.locals.p); pipeline.approve(res.locals.p); res.status(202).json({ ok: true }); });
  app.post('/api/projects/:id/discard-plan', (_req, res) => { idle(res.locals.p); pipeline.discardPlan(res.locals.p); res.json({ ok: true }); });
  app.post('/api/projects/:id/stop', (_req, res) => { pipeline.stop(res.locals.p); res.json({ ok: true }); });
  app.post('/api/projects/:id/resume', (_req, res) => {
    const { p } = res.locals;
    idle(p);
    if (!p.error?.retry) throw fail(400, 'There is nothing to resume.');
    pipeline.start(p, p.error.retry);
    res.status(202).json({ ok: true });
  });
  app.post('/api/projects/:id/budget', (req, res) => {
    const { p } = res.locals;
    p.budget = body(z.object({ budget: z.number().min(1).max(1000) }), req).budget;
    store.save(p);
    res.json({ ok: true });
  });

  app.post('/api/projects/:id/files', upload.single('file'), (req, res) => {
    const { p } = res.locals;
    if (!req.file) throw fail(400, 'Choose a file to upload.');
    if (!/\.(csv|tsv|txt|json|xlsx?|xpt|sas7bdat|sav|dta|parquet|zip)$/i.test(req.file.originalname)) throw fail(400, 'Use CSV, TSV, Excel, JSON, XPT, SAS, SPSS, Stata, Parquet or ZIP.');
    const screen = screenForIdentifiers(req.file.originalname, req.file.buffer);
    if (req.body.confirmed !== 'yes') throw fail(422, 'Confirm that the file is de-identified.', { screen });
    if (screen.found.length && req.body.override !== 'yes') throw fail(422, `This file seems to contain identifiers: ${screen.found.join(', ')}.`, { screen });
    const f = store.addFile(p, { name: req.file.originalname, buffer: req.file.buffer, origin: 'upload', source: 'Uploaded by the scientist', description: String(req.body.description || '').slice(0, 1000) });
    store.log(p, 'You', `Uploaded ${f.name}${screen.found.length ? ' after a warning about possible identifiers' : ''}`);
    res.status(201).json({ id: f.id });
  });
  app.delete('/api/projects/:id/files/:file', (req, res) => {
    idle(res.locals.p);
    const f = res.locals.p.files.find((x) => x.id === req.params.file);
    if (f?.origin !== 'upload') throw fail(400, 'Only files you uploaded can be removed.');
    store.removeFile(res.locals.p, f.id);
    res.json({ ok: true });
  });
  app.get('/api/projects/:id/files/:file', (req, res) => {
    const { p } = res.locals;
    const f = p.files.find((x) => x.id === req.params.file);
    if (!f) throw fail(404, 'File not found.');
    if (f.origin === 'figure') res.type('png').sendFile(store.filePath(p, f));
    else res.download(store.filePath(p, f), f.name);
  });

  app.post('/api/projects/:id/signoff', (req, res) => {
    const { p } = res.locals;
    idle(p);
    const { name } = body(z.object({ name: z.string().trim().min(2, 'Enter your name.').max(200), confirmed: z.literal(true) }), req);
    const v = current(p);
    p.signoff = { name, version: v.number, at: now(), openChecks: v.audit.checks.filter((c) => c.status !== 'pass').map((c) => c.name) };
    store.log(p, 'You', `${name} signed off on version ${v.number}`);
    res.json({ ok: true });
  });
  app.get('/api/projects/:id/export/:kind', async (req, res) => {
    const { p } = res.locals;
    const kind = req.params.kind;
    if (kind === 'record') { res.attachment('research-record.json').json(provenance(p)); return; }
    if (kind === 'code') {
      if (!p.stages.analysis?.code) throw fail(404, 'No analysis has run yet.');
      res.attachment('analysis-code.py').type('text/plain').send(toCode(p));
      return;
    }
    const v = current(p, req.query.version);
    if (kind === 'docx') res.attachment(`manuscript-v${v.number}.docx`).send(await toDocx(store, p, v));
    else if (kind === 'ris') res.attachment('references.ris').type('text/plain').send(toRis(p, v));
    else throw fail(404, 'Unknown export.');
  });

  app.use((err, _req, res, _next) => {
    const status = err.status || (err.code === 'LIMIT_FILE_SIZE' ? 413 : 500);
    if (status >= 500) console.error(err);
    res.status(status).json({ error: err.code === 'LIMIT_FILE_SIZE' ? 'Files can be up to 200 MB.' : status >= 500 ? 'Something went wrong on the server. The terminal has the details.' : err.message, ...err.extra });
  });
  return app;
}

/** What the browser needs. Code, raw output and the full library stay on the server. */
function view(p) {
  const { library, stages, versions, planHistory, lastJob, ...rest } = p;
  const refs = Object.fromEntries(Object.values(library).map((r) => [r.ref, { title: r.title, year: r.year, journal: r.journal, doi: r.doi, pmid: r.pmid, retracted: r.retracted }]));
  const planned = p.plan ? stagesFor(p.plan).map(([key, label]) => ({ key, label, status: stages[key]?.status || 'pending', startedAt: stages[key]?.startedAt, finishedAt: stages[key]?.finishedAt })) : [];
  return {
    ...rest, refs, stages: planned, canDiscardPlan: canDiscard(p), planVersions: planHistory.length + (p.plan ? 1 : 0),
    analysis: stages.analysis?.output || null,
    replication: stages.replication?.output && stages.analysis?.output ? compareReplication(stages.analysis.output, stages.replication.output) : null,
    journals: stages.journals?.output || null,
    // A re-approved plan resets the results an older text depends on, so only show texts that still match.
    versions: versions.filter((v) => v.planVersion === p.plan?.version && (!stagesFor(p.plan).some(([k]) => k === 'analysis') || stages.analysis?.output)).map(({ manuscript, ...v }) => ({ ...v, paper: fullPaper(p, { ...v, manuscript }) })),
    files: p.files.map(({ stored, ...f }) => f),
    events: p.events.slice(-250),
  };
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.join(ROOT, 'server.js')) {
  const store = new Store(config.dataDir);
  const client = config.demo ? new (await import('./demo/client.js')).DemoClient() : makeClient();
  const app = createApp({ store, pipeline: new Pipeline(store, client) });
  app.listen(config.port, config.host, () => {
    console.log(`AI Co-Scientist: http://${config.host === '127.0.0.1' ? 'localhost' : config.host}:${config.port}`);
    console.log(config.demo ? 'Demo mode: scripted agents, one sample study. Add ANTHROPIC_API_KEY to .env for real research.' : `Using ${config.model}`);
  });
}
