import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { Store } from '../src/store.js';
import { Pipeline, planHash } from '../src/pipeline.js';
import { createApp } from '../server.js';
import { DemoClient } from '../demo/client.js';
import { AGENTS } from '../src/agents.js';
import { toDocx, toRis, toCode, provenance } from '../src/export.js';

// Offline stand-ins for Crossref, Europe PMC and OpenAlex.
const TITLES = {
  '10.1214/ss/1009213286': 'Interval Estimation for a Binomial Proportion', '10.1080/00031305.1998.10480550': 'Approximate is Better than "Exact" for Interval Estimation of Binomial Proportions',
  '10.1136/bmj.h5527': 'STARD 2015: an updated list of essential items', '10.1080/01621459.1927.10502953': 'Probable Inference, the Law of Succession, and Statistical Inference',
  '10.1093/biomet/26.4.404': 'The use of confidence or fiducial limits illustrated in the case of the binomial',
};
const realFetch = globalThis.fetch;
const ok = (x) => new Response(JSON.stringify(x), { headers: { 'content-type': 'application/json' } });
globalThis.fetch = /** @type {any} */ (async (url, init) => {
  const u = String(url);
  if (u.startsWith('http://127.0.0.1')) return realFetch(url, init);
  if (u.includes('api.crossref.org')) {
    const doi = decodeURIComponent(u.split('/works/')[1]);
    return TITLES[doi] ? ok({ message: { DOI: doi, title: [TITLES[doi]], author: [{ family: 'Test', given: 'A' }], issued: { 'date-parts': [[2001]] }, 'container-title': ['Journal'] } }) : new Response('', { status: 404 });
  }
  if (u.includes('europepmc')) return ok({ hitCount: 0, resultList: { result: [] } });
  if (u.includes('openalex')) return ok({ results: [] });
  throw new Error(`unexpected request ${u}`);
});

const setup = (client = new DemoClient({ delay: 0 })) => {
  const store = new Store(fs.mkdtempSync(path.join(os.tmpdir(), 'cosci-')));
  return { store, client, pipeline: new Pipeline(store, client) };
};
const toPlan = async (s) => {
  const p = s.store.create({ question: 'AI diagnostics', budget: 5, demo: true });
  await s.pipeline.start(p, { type: 'explore' });
  await s.pipeline.start(p, { type: 'draft_plan', idea: 0, instructions: '' });
  return p;
};

test('question to manuscript: gates hold, checks pass, exports work', async () => {
  const s = setup();
  const p = await toPlan(s);
  assert.equal(p.error, null);
  assert.equal(p.ideas.length, 4);
  assert.equal(p.phase, 'plan');
  assert.equal(p.plan.approvedAt, null);
  assert.ok(!s.client.requests.some((r) => r.system === AGENTS.analysis.system), 'nothing runs before approval');

  await s.pipeline.approve(p);
  assert.equal(p.error, null);
  assert.equal(p.phase, 'manuscript');
  assert.equal(p.plan.hash, planHash(p.plan));
  const v = p.versions[0];
  const byName = Object.fromEntries(v.audit.checks.map((c) => [c.name, c]));
  for (const name of ['References exist', 'Citations support the text', 'Numbers come from code', 'Results replicate', 'Plan was followed']) assert.equal(byName[name].status, 'pass', `${name}: ${byName[name].items}`);
  assert.equal(byName['Text is complete'].status, 'warn'); // funding statement is left for the authors

  const blind = JSON.stringify(s.client.requests.find((r) => r.system === AGENTS.replication.system).messages[0]);
  assert.ok(!blind.includes('87.6') && !blind.includes('39.5'), 'the replicator never sees the original values');

  const docx = await toDocx(s.store, p, v);
  assert.equal(docx.subarray(0, 2).toString(), 'PK');
  assert.equal((toRis(p, v).match(/^TY/gm) || []).length, 5);
  assert.match(toCode(p), /clopper|Clopper/);
  assert.equal(provenance(p).plans.length, 1);
});

test('a failed run keeps finished stages and resumes from the failure', async () => {
  const s = setup();
  const p = await toPlan(s);
  const answer = s.client.answer.bind(s.client);
  let broken = true;
  s.client.answer = async (params, signal) => {
    if (broken && params.system === AGENTS.replication.system) throw Object.assign(new Error('boom'), { status: 500 });
    return answer(params, signal);
  };
  await s.pipeline.approve(p);
  assert.equal(p.error.kind, 'failed');
  assert.equal(p.stages.analysis.status, 'done');
  assert.equal(p.stages.replication.status, 'pending');
  broken = false;
  s.client.requests.length = 0;
  await s.pipeline.start(p, p.error.retry);
  assert.equal(p.phase, 'manuscript');
  assert.ok(!s.client.requests.some((r) => r.system === AGENTS.analysis.system), 'analysis is not repeated');
});

test('the spending cap stops the run before the next model call', async () => {
  const s = setup();
  const p = await toPlan(s);
  p.usage.usd = p.budget;
  const before = s.client.requests.length;
  await s.pipeline.approve(p);
  assert.equal(p.error.kind, 'budget');
  assert.equal(s.client.requests.length, before);
});

test('stop aborts the running agent', async () => {
  const s = setup(new DemoClient({ delay: 5000 }));
  const p = s.store.create({ question: 'x y z', budget: 5, demo: true });
  const done = s.pipeline.start(p, { type: 'explore' });
  assert.throws(() => s.pipeline.start(p, { type: 'explore' }), /already working/);
  setTimeout(() => s.pipeline.stop(p), 20);
  await done;
  assert.equal(p.error.kind, 'stopped');
  assert.equal(p.busy, null);
});

test('an own-data plan waits for an upload instead of inventing data', async () => {
  const s = setup();
  const p = await toPlan(s);
  p.plan.mode = 'uploaded_data';
  p.plan.data_needed = [{ name: 'Cohort', source: 'you', how: 'upload', notes: 'csv' }];
  await s.pipeline.approve(p);
  assert.equal(p.error.kind, 'needs_input');
  assert.match(p.error.message, /Upload/);
  assert.equal(p.stages.analysis.status, 'pending');
});

test('changing the plan after results is recorded, and can be discarded', async () => {
  const s = setup();
  const p = await toPlan(s);
  await s.pipeline.approve(p);
  await s.pipeline.start(p, { type: 'revise_plan', instructions: 'Add a subgroup' });
  assert.equal(p.plan.version, 2);
  assert.equal(p.plan.amendedAfterResults, true);
  assert.equal(p.plan.approvedAt, null);
  s.pipeline.discardPlan(p);
  assert.equal(p.plan.version, 1);
  assert.equal(p.phase, 'manuscript');
  await s.pipeline.start(p, { type: 'revise_plan', instructions: 'Add a subgroup' });
  s.client.requests.length = 0;
  await s.pipeline.approve(p);
  assert.equal(p.versions.at(-1).planVersion, 2);
  assert.ok(!s.client.requests.some((r) => r.system === AGENTS.literature.system), 'unchanged literature questions are reused');
  assert.match(p.versions.at(-1).audit.checks.find((c) => c.name === 'Plan was followed').items[0], /after results/);
});

test('protocol studies skip data and analysis', async () => {
  const s = setup();
  const p = await toPlan(s);
  p.plan.mode = 'protocol';
  s.client.answer = ((orig) => async (params, sig) => {
    const m = await orig(params, sig);
    if (params.system === AGENTS.writing.system) {
      const c = m.content[0].input;
      c.sections = c.sections.map((x) => ({ ...x, body: x.body.replace(/\{\{[^}]*\}\}/g, 'to be measured').replace(/\[\[[^\]]*\]\]/g, '') }));
    }
    return m;
  })(s.client.answer.bind(s.client));
  await s.pipeline.approve(p);
  assert.equal(p.error, null);
  assert.equal(p.stages.analysis, undefined);
  assert.ok(!p.versions[0].audit.checks.some((c) => c.name === 'Results replicate'));
});

test('HTTP: routes, upload screening, sign-off and cross-site protection', async (t) => {
  const s = setup();
  const server = createApp({ ...s, demo: true }).listen(0, '127.0.0.1');
  await new Promise((r) => server.once('listening', r));
  t.after(() => { server.closeAllConnections(); server.close(); });
  const base = `http://127.0.0.1:${/** @type {any} */ (server.address()).port}`;
  const post = (u, b, h = {}) => fetch(base + u, { method: 'POST', headers: { 'content-type': 'application/json', ...h }, body: JSON.stringify(b || {}) });
  const wait = async (id) => { for (let i = 0; i < 400; i++) { const v = await (await fetch(`${base}/api/projects/${id}`)).json(); if (!v.busy) return v; await new Promise((r) => setTimeout(r, 25)); } throw new Error('timeout'); };

  assert.equal((await post('/api/projects', { question: 'hello there' }, { origin: 'https://evil.example' })).status, 403);
  assert.equal((await post('/api/projects', { question: '' })).status, 400);
  const { id } = await (await post('/api/projects', { question: 'AI diagnostics' })).json();
  await wait(id);
  assert.equal((await post(`/api/projects/${id}/approve`)).status, 400);
  assert.equal((await post(`/api/projects/${id}/choose`, { index: 0 })).status, 202);
  await wait(id);

  const up = (csv, extra) => { const f = new FormData(); f.set('file', new Blob([csv]), 'cohort.csv'); for (const [k, v] of Object.entries(extra)) f.set(k, v); return fetch(`${base}/api/projects/${id}/files`, { method: 'POST', body: f }); };
  assert.equal((await up('age,sex\n1,F', {})).status, 422);
  const flagged = await up('Patient Name,MRN,age\nA,1,2', { confirmed: 'yes' });
  assert.equal(flagged.status, 422);
  assert.equal((await flagged.json()).screen.found.length, 2);
  assert.equal((await up('age,sex\n1,F', { confirmed: 'yes' })).status, 201);

  assert.equal((await post(`/api/projects/${id}/approve`)).status, 202);
  const v = await wait(id);
  assert.equal(v.phase, 'manuscript');
  assert.equal(v.versions.length, 1);
  assert.equal(v.replication.every((r) => r.status === 'agrees'), true);
  assert.equal((await post(`/api/projects/${id}/signoff`, { name: 'Dr A' })).status, 400);
  assert.equal((await post(`/api/projects/${id}/signoff`, { name: 'Dr A', confirmed: true })).status, 200);
  for (const k of ['docx', 'ris', 'code', 'record']) assert.equal((await fetch(`${base}/api/projects/${id}/export/${k}`)).status, 200, k);
  assert.equal((await fetch(`${base}/api/projects/${id}`, { method: 'DELETE' })).status, 200);
  assert.equal((await fetch(`${base}/api/projects/${id}`)).status, 404);
});
