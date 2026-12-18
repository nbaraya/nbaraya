// Mercor auto-apply agent.
//
// Runs on your own computer in a visible browser window, signed in as you.
//   node apply.mjs login      sign in once; the session is saved in ./browser-profile
//   node apply.mjs profile    save your Mercor profile text to data/profile.txt
//   node apply.mjs discover   save what the job board looks like, for debugging
//   node apply.mjs apply      score every listing against your profile and apply
//                             to the ones that fit, if applying takes one tap
//
// apply options:
//   --dry-run          score and report, never click Apply
//   --max <n>          stop after n applications in this run (default 100)
//   --threshold <n>    minimum fit score 0-100 (default 35: aggressive)
//   --rescore          re-check listings that an earlier run judged a poor fit
//   --headless         run without a visible window (Cloudflare may block this)

import { chromium } from "playwright";
import Anthropic from "@anthropic-ai/sdk";
import fs from "node:fs";
import path from "node:path";
import readline from "node:readline/promises";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const DATA = path.join(ROOT, "data");
const PROFILE_DIR = path.join(ROOT, "browser-profile");
const PROFILE_TXT = path.join(DATA, "profile.txt");
const STATE_FILE = path.join(DATA, "state.json");
const LOG_CSV = path.join(DATA, "log.csv");
const SHOTS = path.join(DATA, "screenshots");

const BASE = process.env.MERCOR_BASE_URL || "https://work.mercor.com";
const EXPLORE_URL = process.env.MERCOR_EXPLORE_URL || `${BASE}/explore`;
const PROFILE_URL = process.env.MERCOR_PROFILE_URL || `${BASE}/profile`;
const MODEL = process.env.MERCOR_MODEL || "claude-opus-5-5";

// ---------------------------------------------------------------- args

const argv = process.argv.slice(2);
const command = argv[0] || "apply";
const flag = (name) => argv.includes(`--${name}`);
const opt = (name, dflt) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 && argv[i + 1] ? Number(argv[i + 1]) : dflt;
};
const DRY_RUN = flag("dry-run");
const MAX_APPLY = opt("max", 100);
const THRESHOLD = opt("threshold", 35);
const RESCORE = flag("rescore");
const HEADLESS = flag("headless");

fs.mkdirSync(SHOTS, { recursive: true });

// ---------------------------------------------------------------- helpers

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const jitter = (min, max) => sleep(min + Math.random() * (max - min));

async function ask(question) {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const answer = await rl.question(question);
  rl.close();
  return answer;
}

function loadState() {
  try {
    return JSON.parse(fs.readFileSync(STATE_FILE, "utf8"));
  } catch {
    return { jobs: {} };
  }
}
function saveState(state) {
  fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 2));
}

function logRow(row) {
  const cols = ["time", "status", "score", "title", "url", "reason"];
  if (!fs.existsSync(LOG_CSV)) fs.writeFileSync(LOG_CSV, cols.join(",") + "\n");
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""').replace(/\s+/g, " ")}"`;
  fs.appendFileSync(LOG_CSV, cols.map((c) => esc(row[c])).join(",") + "\n");
}

async function launch() {
  const opts = {
    headless: HEADLESS,
    viewport: { width: 1400, height: 950 },
    args: ["--disable-blink-features=AutomationControlled"],
  };
  if (process.env.MERCOR_CHROME_PATH) {
    return chromium.launchPersistentContext(PROFILE_DIR, { ...opts, executablePath: process.env.MERCOR_CHROME_PATH });
  }
  // Prefer the installed Google Chrome: Cloudflare is friendlier to it.
  try {
    return await chromium.launchPersistentContext(PROFILE_DIR, { ...opts, channel: "chrome" });
  } catch {
    return await chromium.launchPersistentContext(PROFILE_DIR, opts);
  }
}

async function pageText(page) {
  return (await page.locator("body").innerText().catch(() => "")).trim();
}

const LOGIN_HINTS = /sign in|log in|continue with google|enter your email/i;

async function looksSignedOut(page) {
  if (/login|signin|sign-in|auth/i.test(page.url())) return true;
  const text = (await pageText(page)).slice(0, 3000);
  return LOGIN_HINTS.test(text) && text.length < 1500;
}

async function ensureSignedIn(page) {
  if (!(await looksSignedOut(page))) return;
  console.log("\nYou look signed out. Sign in to Mercor in the browser window.");
  await ask("Press Enter here once you can see your Mercor dashboard... ");
}

// ---------------------------------------------------------------- profile

async function captureProfile(page) {
  await page.goto(PROFILE_URL, { waitUntil: "domcontentloaded" });
  await sleep(4000);
  await ensureSignedIn(page);
  console.log(
    "\nOpen the page that shows your Mercor profile (resume, experience, skills) in the browser." +
      "\nIf it is already showing, leave it as it is.",
  );
  await ask("Press Enter here when your profile is on screen... ");
  await autoScroll(page);
  let text = await pageText(page);

  const extra = path.join(ROOT, "resume.txt");
  if (fs.existsSync(extra)) {
    text += "\n\n--- resume.txt ---\n" + fs.readFileSync(extra, "utf8");
  }
  if (text.length < 300) {
    console.log("\nThat page had very little text. Paste your resume into resume.txt and run again.");
  }
  fs.writeFileSync(PROFILE_TXT, text);
  console.log(`Saved ${text.length} characters of profile text to ${PROFILE_TXT}`);
  return text;
}

// ---------------------------------------------------------------- listings

async function autoScroll(page, rounds = 40) {
  let lastHeight = 0;
  for (let i = 0; i < rounds; i++) {
    const height = await page.evaluate(() => {
      // Scroll the window and any scrollable panes (many job boards scroll a div).
      window.scrollTo(0, document.body.scrollHeight);
      for (const el of document.querySelectorAll("*")) {
        if (el.scrollHeight > el.clientHeight + 50 && /(auto|scroll)/.test(getComputedStyle(el).overflowY)) {
          el.scrollTop = el.scrollHeight;
        }
      }
      return document.body.scrollHeight;
    });
    // Click "Load more" / "Show more" if the board paginates that way.
    const more = page.getByRole("button", { name: /load more|show more|see more|view more/i }).first();
    if (await more.isVisible().catch(() => false)) {
      await more.click().catch(() => {});
      await sleep(1500);
      continue;
    }
    await sleep(900);
    if (height === lastHeight && i > 3) break;
    lastHeight = height;
  }
}

const JOB_HREF = /\/(jobs?|listings?|explore|opportunit(y|ies)|roles?)\/[^/?#]+|list_[A-Za-z0-9]+/i;

async function collectListings(page) {
  await page.goto(EXPLORE_URL, { waitUntil: "domcontentloaded" });
  await sleep(5000);
  await ensureSignedIn(page);
  if (!page.url().startsWith(EXPLORE_URL)) {
    await page.goto(EXPLORE_URL, { waitUntil: "domcontentloaded" });
    await sleep(4000);
  }
  await autoScroll(page);

  const links = await page.evaluate(() =>
    [...document.querySelectorAll("a[href]")].map((a) => ({
      href: a.href,
      text: (a.innerText || a.getAttribute("aria-label") || "").trim().slice(0, 200),
    })),
  );
  const seen = new Map();
  for (const { href, text } of links) {
    let url;
    try {
      url = new URL(href);
    } catch {
      continue;
    }
    if (url.hostname !== new URL(BASE).hostname && !url.hostname.endsWith("mercor.com")) continue;
    if (!JOB_HREF.test(url.pathname + url.search)) continue;
    if (url.href.replace(/\/$/, "") === EXPLORE_URL.replace(/\/$/, "")) continue;
    const key = url.origin + url.pathname;
    if (!seen.has(key)) seen.set(key, { url: key, title: text.split("\n")[0] });
  }
  return [...seen.values()];
}

// ---------------------------------------------------------------- scoring

let client = null;
let claudeDown = false;

const SCORE_SCHEMA = {
  type: "object",
  properties: {
    fit_score: { type: "integer", description: "0-100: how well the candidate fits this role" },
    should_apply: { type: "boolean" },
    reason: { type: "string", description: "One sentence on why." },
  },
  required: ["fit_score", "should_apply", "reason"],
  additionalProperties: false,
};

function systemPrompt(profile) {
  return [
    {
      type: "text",
      text:
        "You screen job listings for one candidate on Mercor, a marketplace for expert contract work " +
        "(often AI-training work such as writing, reviewing or grading model outputs in a domain).\n\n" +
        "The candidate wants to apply aggressively: recommend applying whenever they could plausibly " +
        "qualify through their domain expertise, education, work history, languages or skills, even if " +
        "they do not meet every listed requirement. Say no only when the role clearly needs credentials, " +
        "a specialty, a language or a location they do not have.\n\n" +
        "Score fit_score from 0 to 100. Set should_apply to true when fit_score is 35 or more.\n\n" +
        "<candidate_profile>\n" +
        profile.slice(0, 60000) +
        "\n</candidate_profile>",
      cache_control: { type: "ephemeral" },
    },
  ];
}

function keywordScore(profile, job) {
  const words = (s) =>
    new Set(
      s
        .toLowerCase()
        .match(/[a-z][a-z+#.-]{3,}/g)
        ?.filter((w) => !STOP.has(w)) ?? [],
    );
  const p = words(profile);
  const j = [...words(job)];
  const hits = j.filter((w) => p.has(w));
  const score = Math.min(100, Math.round((hits.length / Math.max(15, j.length * 0.25)) * 100));
  return { fit_score: score, should_apply: score >= THRESHOLD, reason: `keyword overlap: ${hits.slice(0, 8).join(", ")}` };
}
const STOP = new Set(
  "with that this from have your will work about their they them were been more than what when which into also must able including other experience years role team hours week per".split(
    " ",
  ),
);

async function scoreJob(profile, jobText) {
  if (!claudeDown) {
    try {
      client ??= new Anthropic();
      const response = await client.beta.messages.create({
        model: MODEL,
        max_tokens: 2000,
        betas: ["server-side-fallback-2026-07-01"],
        fallbacks: "default",
        output_config: { effort: "low", format: { type: "json_schema", schema: SCORE_SCHEMA } },
        system: systemPrompt(profile),
        messages: [{ role: "user", content: `<job_listing>\n${jobText.slice(0, 20000)}\n</job_listing>` }],
      });
      if (response.stop_reason === "refusal") {
        return { fit_score: 0, should_apply: false, reason: "model declined to score this listing" };
      }
      const text = response.content.find((b) => b.type === "text")?.text ?? "";
      return JSON.parse(text);
    } catch (error) {
      if (error instanceof Anthropic.AuthenticationError || /credentials|api key/i.test(String(error?.message))) {
        claudeDown = true;
        console.warn(
          "\n[!] No Claude API credentials found, so matching falls back to keyword overlap." +
            "\n    For matching based on your expertise, run `ant auth login` or set ANTHROPIC_API_KEY.\n",
        );
      } else if (error instanceof Anthropic.RateLimitError) {
        await sleep(20000);
        return scoreJob(profile, jobText);
      } else {
        console.warn(`  scoring error (${error?.status ?? ""} ${error?.message ?? error}); using keyword overlap`);
      }
    }
  }
  return keywordScore(profile, jobText);
}

// ---------------------------------------------------------------- applying

const APPLIED_TEXT =
  /application (submitted|received|sent|complete)|you('ve| have) applied|applied successfully|thanks for applying|thank you for applying|we('ve| have) received your application|already applied/i;
const MORE_STEPS_TEXT =
  /start (the |your )?interview|begin (the |your )?interview|ai interview|record (a |your )?video|upload (a |your )?(resume|cv|file)|take (the |an )?assessment|start (the |your )?assessment|complete (the |your )?(assessment|form|questions)|answer (the |these |a few )?questions/i;

function applyButton(page) {
  return page
    .locator("button, a, [role=button]")
    .filter({ hasText: /^\s*(1-click apply|one[- ]click apply|quick apply|apply now|apply|apply for (this )?(role|job|position))\s*$/i })
    .filter({ visible: true })
    .first();
}

async function alreadyApplied(page) {
  const btn = page
    .locator("button, a, [role=button], span, div")
    .filter({ hasText: /^\s*(applied|application submitted|in review|under review)\s*$/i })
    .filter({ visible: true })
    .first();
  return btn.isVisible().catch(() => false);
}

async function openDialog(page) {
  const dlg = page.locator("[role=dialog], [role=alertdialog], [aria-modal=true]").filter({ visible: true }).last();
  return (await dlg.count()) ? dlg : null;
}

async function dialogNeedsInput(dlg) {
  const fillable = dlg.locator(
    "input:not([type=hidden]):not([type=checkbox]):not([type=radio]), textarea, select, input[type=file], [contenteditable=true]",
  );
  const n = await fillable.count();
  for (let i = 0; i < n; i++) {
    const el = fillable.nth(i);
    if (!(await el.isVisible().catch(() => false))) continue;
    const val = await el.inputValue().catch(() => "");
    const required = (await el.getAttribute("required")) !== null || (await el.getAttribute("aria-required")) === "true";
    if (!val && required) return true;
    if ((await el.getAttribute("type")) === "file") return true;
  }
  return false;
}

// Click Apply; succeed only if that (plus at most one plain confirmation) submits it.
async function tryOneTapApply(page, slug) {
  const startUrl = page.url();
  const btn = applyButton(page);
  if (!(await btn.isVisible().catch(() => false))) return { status: "no_apply_button" };

  const popupPromise = page.context().waitForEvent("page", { timeout: 4000 }).catch(() => null);
  await btn.click();
  await sleep(3500);

  const popup = await popupPromise;
  if (popup) {
    await popup.close().catch(() => {});
    return { status: "needs_more_steps", reason: "Apply opened a new window" };
  }

  let dlg = await openDialog(page);
  if (dlg) {
    const dlgText = await dlg.innerText().catch(() => "");
    if (APPLIED_TEXT.test(dlgText)) return { status: "applied" };
    if (MORE_STEPS_TEXT.test(dlgText) || (await dialogNeedsInput(dlg))) {
      await shot(page, slug, "needs-more");
      await page.keyboard.press("Escape").catch(() => {});
      return { status: "needs_more_steps", reason: firstLine(dlgText) };
    }
    // A plain confirmation dialog: one more click on Submit / Confirm / Apply is still one tap.
    const confirm = dlg
      .locator("button, [role=button]")
      .filter({ hasText: /^\s*(submit|submit application|confirm|yes|apply|apply now)\s*$/i })
      .filter({ visible: true })
      .first();
    if (await confirm.isVisible().catch(() => false)) {
      await confirm.click();
      await sleep(3500);
    }
  }

  const text = await pageText(page);
  dlg = await openDialog(page);
  const dlgText = dlg ? await dlg.innerText().catch(() => "") : "";
  if (APPLIED_TEXT.test(dlgText) || APPLIED_TEXT.test(text) || (await alreadyApplied(page))) {
    await page.keyboard.press("Escape").catch(() => {});
    return { status: "applied" };
  }
  if (page.url() !== startUrl || MORE_STEPS_TEXT.test(dlgText)) {
    await shot(page, slug, "needs-more");
    return { status: "needs_more_steps", reason: `went to ${page.url()}` };
  }
  await shot(page, slug, "unclear");
  return { status: "unclear", reason: "clicked Apply, no confirmation seen; check the screenshot" };
}

const firstLine = (s) => s.trim().split("\n").find(Boolean)?.slice(0, 120) ?? "";
const slugOf = (url) => url.split("/").filter(Boolean).pop().replace(/[^\w-]/g, "_").slice(0, 60);
async function shot(page, slug, tag) {
  await page.screenshot({ path: path.join(SHOTS, `${slug}-${tag}.png`), fullPage: false }).catch(() => {});
}

// ---------------------------------------------------------------- commands

async function cmdLogin() {
  const ctx = await launch();
  const page = ctx.pages()[0] ?? (await ctx.newPage());
  await page.goto(BASE, { waitUntil: "domcontentloaded" });
  console.log("Sign in to Mercor in the browser window (Google or email code both work).");
  await ask("Press Enter here once you are signed in... ");
  console.log(`Session saved in ${PROFILE_DIR}. You won't need to sign in again until it expires.`);
  await ctx.close();
}

async function cmdProfile() {
  const ctx = await launch();
  const page = ctx.pages()[0] ?? (await ctx.newPage());
  await captureProfile(page);
  await ctx.close();
}

async function cmdDiscover() {
  const ctx = await launch();
  const page = ctx.pages()[0] ?? (await ctx.newPage());
  const responses = [];
  page.on("response", async (r) => {
    if ((r.headers()["content-type"] || "").includes("json")) responses.push(r.url());
  });
  const listings = await collectListings(page);
  const dir = path.join(DATA, "discover");
  fs.mkdirSync(dir, { recursive: true });
  await page.screenshot({ path: path.join(dir, "explore.png"), fullPage: true }).catch(() => {});
  fs.writeFileSync(path.join(dir, "explore.html"), await page.content());
  fs.writeFileSync(path.join(dir, "listings.json"), JSON.stringify(listings, null, 2));
  fs.writeFileSync(path.join(dir, "json-requests.txt"), [...new Set(responses)].join("\n"));
  console.log(`Found ${listings.length} listing links. Saved page dump to ${dir}`);
  if (listings[0]) {
    await page.goto(listings[0].url, { waitUntil: "domcontentloaded" });
    await sleep(4000);
    await page.screenshot({ path: path.join(dir, "listing.png"), fullPage: true }).catch(() => {});
    fs.writeFileSync(path.join(dir, "listing.txt"), await pageText(page));
    console.log(`Apply button found on first listing: ${await applyButton(page).isVisible().catch(() => false)}`);
  }
  await ctx.close();
}

async function cmdApply() {
  const state = loadState();
  const ctx = await launch();
  const page = ctx.pages()[0] ?? (await ctx.newPage());

  const profile = fs.existsSync(PROFILE_TXT) ? fs.readFileSync(PROFILE_TXT, "utf8") : await captureProfile(page);

  console.log(`\nCollecting listings from ${EXPLORE_URL} ...`);
  const listings = await collectListings(page);
  console.log(`Found ${listings.length} listings.${DRY_RUN ? " (dry run: nothing will be submitted)" : ""}\n`);
  if (!listings.length) {
    console.log("No listings found. Run `npm run discover` and check data/discover/ to see what the page looked like.");
    await ctx.close();
    return;
  }

  const DONE = new Set(["applied", "already_applied", "needs_more_steps"]);
  const counts = {};
  let applied = 0;

  for (const [i, job] of listings.entries()) {
    if (applied >= MAX_APPLY) {
      console.log(`Reached --max ${MAX_APPLY}; stopping.`);
      break;
    }
    const prev = state.jobs[job.url];
    if (prev && (DONE.has(prev.status) || (prev.status === "not_a_fit" && !RESCORE))) continue;

    const tag = `[${i + 1}/${listings.length}]`;
    try {
      await page.goto(job.url, { waitUntil: "domcontentloaded" });
      await sleep(3000);
      const text = await pageText(page);
      const title = firstLine(text) || job.title;
      const record = { title, url: job.url, at: new Date().toISOString() };

      if (await alreadyApplied(page)) {
        Object.assign(record, { status: "already_applied" });
      } else if (!(await applyButton(page).isVisible().catch(() => false))) {
        Object.assign(record, { status: "no_apply_button", reason: "no one-tap Apply button on the page" });
      } else {
        const fit = await scoreJob(profile, text);
        Object.assign(record, { score: fit.fit_score, reason: fit.reason });
        if (!(fit.should_apply || fit.fit_score >= THRESHOLD)) {
          record.status = "not_a_fit";
        } else if (DRY_RUN) {
          record.status = "would_apply";
        } else {
          const result = await tryOneTapApply(page, slugOf(job.url));
          record.status = result.status;
          if (result.reason) record.reason = `${record.reason} | ${result.reason}`;
          if (result.status === "applied") applied++;
          await jitter(4000, 9000); // pace applications like a person would
        }
      }

      if (!DRY_RUN) state.jobs[job.url] = record;
      saveState(state);
      logRow({ time: record.at, ...record });
      counts[record.status] = (counts[record.status] || 0) + 1;
      console.log(`${tag} ${record.status.padEnd(16)} ${String(record.score ?? "").padStart(3)}  ${title.slice(0, 70)}`);
    } catch (error) {
      console.log(`${tag} error            ${job.url}: ${error.message}`);
      counts.error = (counts.error || 0) + 1;
    }
  }

  console.log("\nSummary:", counts);
  console.log(`Full log: ${LOG_CSV}`);
  await ctx.close();
}

const commands = { login: cmdLogin, profile: cmdProfile, discover: cmdDiscover, apply: cmdApply };
if (!commands[command]) {
  console.log("Usage: node apply.mjs <login|profile|discover|apply> [--dry-run] [--max n] [--threshold n] [--rescore]");
  process.exit(1);
}
await commands[command]();
