import test from 'node:test';
import assert from 'node:assert/strict';
import { z } from 'zod';
import { numbersIn, isPrinted, untracedNumbers, manuscriptProblems, renderManuscript, compareReplication, vancouver } from '../src/audit.js';
import { allowedDataUrl, screenForIdentifiers, similarity, toCsv } from '../src/sources.js';
import { blocksHtml } from '../src/markup.js';
import { runAgent } from '../src/llm.js';

const analysis = {
  findings: [{ id: 'F1', kind: 'primary', statement: '', definition: '', values: [{ key: 'or', label: 'OR', value: 1.4213, display: '1.42 (95% CI 1.10 to 1.83; p<0.001)' }] }],
  tables: [], figures: [{ id: 'Figure1' }], deviations: [],
};
const project = { library: { R1: { ref: 'R1', authors: ['Doe J'], title: 'One', year: 2020, journal: 'J' }, R2: { ref: 'R2', authors: [], title: 'Two', retracted: true, journal: '' }, R3: { ref: 'R3', authors: ['Roe A'], title: 'Three', journal: 'K' } } };
const paper = (body, heading = 'Results') => ({ title: 'T', keywords: [], sections: [{ heading: 'Abstract', body: 'x' }, { heading, body }] });

test('reported numbers must appear in the printed output, allowing for rounding and percentages', () => {
  assert.deepEqual(untracedNumbers(analysis, 'OR 1.42130 CI 1.0979 1.8342'), []);
  assert.deepEqual(untracedNumbers(analysis, 'OR 1.42130 CI 1.0979 1.9342'), ['F1.or display: 1.83']);
  assert.ok(untracedNumbers(analysis, '').length >= 3);
  assert.ok(isPrinted({ value: 87.6, decimals: 1 }, [0.8761]));
  assert.ok(!isPrinted({ value: 87.6, decimals: 1 }, [0.8771]));
  assert.deepEqual(numbersIn('n=1,234 fell \u22120.5').map((n) => n.value), [1234, -0.5]);
});

test('manuscripts cannot cite unknown or retracted papers, or name results that do not exist', () => {
  const p = (b) => manuscriptProblems(paper(b), project, analysis).join(' ');
  assert.equal(p('Odds {{F1.or}} [@R1,@R3].\n\n[[Figure1]]'), '');
  assert.match(p('x [@R9]'), /not in the library/);
  assert.match(p('x [@R2]'), /retracted/);
  assert.match(p('{{F2.or}}'), /does not match/);
  assert.match(p('[[Table4]]'), /does not exist/);
  assert.match(p('The odds ratio was 1.42.'), /typed by hand/);
  assert.match(p('x @R1 says'), /form/);
  assert.deepEqual(manuscriptProblems(paper('At odds of 1.42'), { ...project, plan: { design: 'odds 1.42' } }, analysis), []);
});

test('citations are numbered in order of appearance and ranges are compressed', () => {
  const lib = Object.fromEntries([1, 2, 3, 4].map((i) => [`R${i}`, { ...project.library.R1, ref: `R${i}` }]));
  const r = renderManuscript(paper('a [@R3] b [@R1,@R2,@R3] {{F1.or}}'), { library: lib }, analysis);
  assert.equal(r.sections[1].body, 'a [1] b [1-3] 1.42 (95% CI 1.10 to 1.83; p<0.001)');
  assert.deepEqual(r.references.map((x) => x.ref), ['R3', 'R1', 'R2']);
  assert.equal(vancouver({ authors: ['Doe J'], title: 'One.', journal: 'J', year: 2020, volume: '3', issue: '2', pages: '1-9', doi: '10.1/x' }), 'Doe J. One. J. 2020;3(2):1-9. doi:10.1/x');
});

test('replication comparison separates agreement, difference and gaps', () => {
  const run = (value) => compareReplication(analysis, { values: value === undefined ? [] : [{ finding: 'F1', key: 'or', value, note: '' }] })[0].status;
  assert.equal(run(1.4214), 'agrees');
  assert.equal(run(1.6), 'differs');
  assert.equal(run(null), 'not_repeated');
  assert.equal(run(undefined), 'not_repeated');
});

test('downloads are limited to approved hosts over https', () => {
  assert.ok(allowedDataUrl('https://wwwn.cdc.gov/Nchs/x.XPT'));
  for (const u of ['http://cdc.gov/x', 'https://evilcdc.gov/x', 'https://cdc.gov.evil.com/x', 'https://169.254.169.254/', 'https://localhost/', 'file:///etc/passwd', 'https://cdc.gov:8443/x', 'https://a@cdc.gov/x', 'nope']) assert.ok(!allowedDataUrl(u), u);
});

test('uploads are screened for identifiers', () => {
  assert.deepEqual(screenForIdentifiers('a.csv', Buffer.from('age,sex,outcome\n4,F,1')).found, []);
  assert.equal(screenForIdentifiers('a.csv', Buffer.from('First Name,DOB,x\na,b,c@d.org')).found.length, 3);
  assert.equal(screenForIdentifiers('a.xlsx', Buffer.from('')).checked, false);
});

test('small helpers', () => {
  assert.equal(toCsv([{ a: 'x,"y"', b: null }]), 'a,b\n"x,""y""",');
  assert.ok(similarity('Interval Estimation for a Binomial Proportion', 'Interval estimation for a binomial proportion.') > 0.9);
  assert.equal(blocksHtml('<img src=x onerror=1>\n\n- **a**\n- b'), '<p>&lt;img src=x onerror=1&gt;</p><ul><li><strong>a</strong></li><li>b</li></ul>');
});

// ---------- the agent loop ----------

const loop = (replies, extra = {}) => {
  const requests = [];
  const client = { beta: { messages: { stream: (params) => { requests.push(structuredClone(params)); const r = replies[requests.length - 1]; return { finalMessage: async () => { if (r instanceof Error) throw r; return { usage: { input_tokens: 1000, output_tokens: 1000 }, model: 'claude-opus-5-6', ...r }; } }; } } } };
  const project = { usage: { usd: 0, input: 0, output: 0, calls: 0 }, budget: 5 };
  const store = /** @type {any} */ ({ log() {}, save() {} });
  return { requests, project, run: runAgent({ client, store, project, agent: 'T', system: 's', input: 'go', schema: z.object({ n: z.number() }), ...extra }) };
};
const submit = (input, id = 'a') => ({ stop_reason: 'tool_use', content: [{ type: 'tool_use', id, name: 'submit', input }] });

test('invalid submissions go back to the agent, and the container is reused', async () => {
  const l = loop([{ ...submit({ n: 'x' }), container: { id: 'c1' } }, submit({ n: 3 })]);
  assert.equal((await l.run).result.n, 3);
  assert.equal(l.requests[1].container, 'c1');
  assert.equal(l.requests[1].messages.at(-1).content[0].is_error, true);
  assert.ok(Math.abs(l.project.usage.usd - 2 * 0.024) < 1e-9);
});
test('paused turns continue without an extra message; a dropped stream is retried', async () => {
  const l = loop([{ stop_reason: 'pause_turn', content: [] }, new Error('socket'), submit({ n: 1 })]);
  assert.equal((await l.run).result.n, 1);
  assert.equal(l.requests[1].messages.at(-1).role, 'assistant');
});
test('an agent that stops without submitting is asked twice, then fails', async () => {
  const quiet = { stop_reason: 'end_turn', content: [{ type: 'text', text: 'done' }] };
  await assert.rejects(loop([quiet, quiet, quiet]).run, /without submitting/);
});
test('refusals and truncated replies never run tools', async () => {
  await assert.rejects(loop([{ ...submit({ n: 1 }), stop_reason: 'refusal', stop_details: { explanation: 'no' } }]).run, /no/);
  await assert.rejects(loop([{ ...submit({ n: 1 }), stop_reason: 'max_tokens' }]).run, /ran out of room/);
});
test('printed output reaches the checks', async () => {
  const code = { stop_reason: 'tool_use', content: [
    { type: 'server_tool_use', id: 's', name: 'bash_code_execution', input: { command: 'python x' } },
    { type: 'bash_code_execution_tool_result', tool_use_id: 's', content: { stdout: '42', stderr: '', return_code: 0, content: [{ type: 'bash_code_execution_output', file_id: 'f1' }] } },
    { type: 'tool_use', id: 'a', name: 'submit', input: { n: 42 } }] };
  const r = await loop([code], { check: (_x, { stdout }) => (stdout.includes('42') ? [] : ['missing']) }).run;
  assert.deepEqual(r.outputFiles, ['f1']);
  assert.equal(r.executions[0].code, 'python x');
});
