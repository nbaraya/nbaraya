import 'dotenv/config';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const env = process.env;

export const config = {
  port: Number(env.PORT || 3000),
  host: env.HOST || '127.0.0.1',
  dataDir: path.resolve(env.DATA_DIR || path.join(ROOT, 'data')),
  model: env.COSCIENTIST_MODEL || 'claude-opus-5-6',
  defaultBudget: Number(env.DEFAULT_BUDGET_USD || 25),
  demo: env.DEMO === '1' || !(env.ANTHROPIC_API_KEY || env.ANTHROPIC_AUTH_TOKEN || env.ANTHROPIC_PROFILE),
  openAlexKey: env.OPENALEX_API_KEY || '',
  extraDataHosts: (env.EXTRA_DATA_HOSTS || '').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean),
  crossrefGapMs: Number(env.CROSSREF_GAP_MS ?? 350),
  maxDatasetBytes: 200 * 1024 * 1024,
};

// USD per million tokens. Used for the running estimate and the budget stop, not for billing.
const PRICES = {
  'claude-opus-5-6': { in: 4, out: 20, cacheRead: 0.2, cacheWrite: 5 },
  'claude-opus-5-5': { in: 4, out: 20, cacheRead: 0.2, cacheWrite: 5 },
  'claude-sonnet-5-6': { in: 2, out: 10, cacheRead: 0.1, cacheWrite: 2.5 },
  'claude-fable-5-2': { in: 8, out: 40, cacheRead: 0.2, cacheWrite: 10 },
};
// An unknown model is priced at the highest known rate so the budget stop errs on the early side.
export const priceFor = (model) => PRICES[model] || PRICES['claude-fable-5-2'];
