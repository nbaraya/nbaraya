// One agent run: a streaming tool loop that ends when the agent calls `submit` with output
// that passes the zod schema. The same mechanism works for every agent, with or without server tools.
import Anthropic from '@anthropic-ai/sdk';
import { z } from 'zod';
import { config, priceFor } from './config.js';

export class Stopped extends Error {}
export class BudgetExceeded extends Error {}

const BETAS = ['server-side-fallback-2026-07-01'];
const MAX_TURNS = 60;

export const SERVER_TOOLS = {
  code: { type: 'code_execution_20260521', name: 'code_execution' },
  web: { type: 'web_search_20260318', name: 'web_search', max_uses: 12 },
};

export function makeClient() {
  return new Anthropic({ maxRetries: 4 });
}

/**
 * @param {object} o
 * @param {any} o.client Anthropic client (or the demo stand-in)
 * @param {import('./store.js').Store} o.store
 * @param {any} o.project
 * @param {string} o.agent display name used in the activity log
 * @param {string} o.system
 * @param {string | any[]} o.input
 * @param {z.ZodType} o.schema shape of the submitted result
 * @param {Array<{name: string, description: string, schema: z.ZodType, run: Function}>} [o.tools]
 * @param {any[]} [o.serverTools]
 * @param {'low'|'medium'|'high'} [o.effort]
 * @param {AbortSignal} [o.signal]
 * @param {(result: any, ctx: {stdout: string}) => string[]} [o.check] extra checks; returned problems go back to the agent
 */
export async function runAgent(o) {
  const { client, store, project, agent, signal } = o;
  const tools = o.tools || [];
  const byName = new Map(tools.map((t) => [t.name, t]));
  /** @type {any[]} */
  const toolDefs = [
    ...tools.map((t) => toolDef(t.name, t.description, t.schema)),
    toolDef('submit', 'Submit your finished work. Call this exactly once, when everything is complete. This ends your task.', o.schema),
    ...(o.serverTools || []),
  ];

  /** @type {any[]} */
  const messages = [{ role: 'user', content: o.input }];
  let container;
  let jsonRetries = 0;
  let nudges = 0;
  let rejections = 0;
  const executions = []; // code the agent ran and what it printed
  const outputFiles = []; // files left in $OUTPUT_DIR

  for (let turn = 0; turn < MAX_TURNS; turn++) {
    if (signal?.aborted) throw new Stopped('Stopped by you.');
    if (project.usage.usd >= project.budget) {
      throw new BudgetExceeded(`This project reached its $${project.budget} spending cap. Raise the cap to continue from here.`);
    }

    let msg;
    try {
      const stream = client.beta.messages.stream({
        model: config.model,
        max_tokens: 64000,
        betas: BETAS,
        fallbacks: 'default',
        cache_control: { type: 'ephemeral' },
        output_config: { effort: o.effort || 'medium' },
        system: o.system,
        tools: toolDefs,
        messages,
        ...(container ? { container } : {}),
      }, { signal });
      msg = await stream.finalMessage();
      jsonRetries = 0;
    } catch (err) {
      if (signal?.aborted) throw new Stopped('Stopped by you.');
      // Unparseable tool input or a dropped connection: re-issue the turn. API errors are real.
      if (err instanceof Anthropic.APIError || jsonRetries++ >= 2) throw err;
      store.log(project, agent, 'The connection dropped; trying that step again.');
      continue;
    }

    trackUsage(project, msg);
    if (msg.container?.id) container = msg.container.id;
    collectExecutions(msg.content, executions, outputFiles, (text) => store.log(project, agent, text));

    if (msg.stop_reason === 'refusal') {
      const why = msg.stop_details?.explanation || 'The model declined this request.';
      throw new Error(`${agent} could not continue: ${why}`);
    }
    if (msg.stop_reason === 'max_tokens') throw new Error(`${agent} ran out of room in one reply. Narrow the scope and try again.`);
    messages.push({ role: 'assistant', content: msg.content });
    if (msg.stop_reason === 'pause_turn') continue;

    const calls = msg.content.filter((b) => b.type === 'tool_use');
    if (msg.stop_reason !== 'tool_use' || !calls.length) {
      if (nudges++ >= 2) throw new Error(`${agent} finished without submitting its work.`);
      messages.push({ role: 'user', content: 'Your work only counts once you call the `submit` tool. Call it now with your complete result.' });
      continue;
    }

    let accepted;
    const results = await Promise.all(calls.map(async (call) => {
      const reply = (content, is_error = false) => ({ type: 'tool_result', tool_use_id: call.id, content, is_error });
      /** @type {any} */
      const def = call.name === 'submit' ? { schema: o.schema } : byName.get(call.name);
      if (!def) return reply(`There is no tool called ${call.name}.`, true);
      const parsed = def.schema.safeParse(call.input);
      if (!parsed.success) return reply(`Invalid input:\n${z.prettifyError(parsed.error)}`, true);
      if (call.name === 'submit') {
        const problems = o.check ? o.check(parsed.data, { stdout: stdoutOf(executions) }) : [];
        // After three rejections accept it: the audit reports what is still wrong to the scientist.
        if (problems.length && rejections++ < 3) {
          return reply(`Not accepted yet. Fix these and submit again:\n- ${problems.join('\n- ')}`, true);
        }
        accepted = parsed.data;
        return reply('Received.');
      }
      try {
        const out = await def.run(parsed.data);
        return reply(typeof out === 'string' ? out : JSON.stringify(out));
      } catch (err) {
        if (signal?.aborted) throw new Stopped('Stopped by you.');
        return reply(`Error: ${err.message}`, true);
      }
    }));
    store.save(project);
    if (accepted !== undefined) return { result: accepted, executions, stdout: stdoutOf(executions), outputFiles };
    messages.push({ role: 'user', content: results });
  }
  throw new Error(`${agent} did not finish within ${MAX_TURNS} steps.`);
}

function toolDef(name, description, schema) {
  const { $schema, ...input_schema } = z.toJSONSchema(schema, { io: 'input' });
  return { name, description, input_schema, eager_input_streaming: true };
}

const stdoutOf = (executions) => executions.map((e) => e.stdout).join('\n');

function collectExecutions(content, executions, outputFiles, log) {
  const code = new Map();
  for (const b of content) {
    if (b.type === 'server_tool_use') {
      code.set(b.id, b.input?.command || b.input?.code || b.input?.file_text || '');
      if (b.name === 'web_search' && b.input?.query) log(`Searched the web: ${b.input.query}`);
      // Scripts are usually written as a file, then run: keep the file body in the record too.
      if (b.name === 'text_editor_code_execution' && b.input?.file_text) {
        executions.push({ code: `# ${b.input.path || 'file'}\n${b.input.file_text}`, stdout: '', stderr: '', ok: true });
      }
    } else if (b.type === 'bash_code_execution_tool_result' || b.type === 'code_execution_tool_result') {
      const r = b.content;
      if (r?.stdout === undefined) continue; // tool-level error object
      executions.push({ code: code.get(b.tool_use_id) || '', stdout: r.stdout, stderr: r.stderr || '', ok: r.return_code === 0 });
      for (const f of r.content || []) if (f.file_id) outputFiles.push(f.file_id);
      log(r.return_code === 0 ? 'Ran analysis code' : 'Analysis code raised an error; revising it');
    }
  }
}

function trackUsage(project, msg) {
  // With a fallback, `iterations` lists every model that ran; each is billed at its own rate.
  const parts = msg.usage.iterations?.length ? msg.usage.iterations : [msg.usage];
  let usd = 0;
  for (const u of parts) {
    const p = priceFor(u.model || msg.model || config.model);
    usd += ((u.input_tokens || 0) * p.in + (u.output_tokens || 0) * p.out
      + (u.cache_read_input_tokens || 0) * p.cacheRead + (u.cache_creation_input_tokens || 0) * p.cacheWrite) / 1e6;
    project.usage.input += (u.input_tokens || 0) + (u.cache_read_input_tokens || 0) + (u.cache_creation_input_tokens || 0);
    project.usage.output += u.output_tokens || 0;
  }
  usd += (msg.usage.server_tool_use?.web_search_requests || 0) * 0.01;
  project.usage.usd += usd;
  project.usage.calls += 1;
}
