# IM Clinical Reasoning Coach

A small chat web app that runs the [AI Tutor master prompt](../ai-tutor-internal-medicine-prompt.md) as a deliberate-practice coach for internal medicine residents. Built with Next.js (App Router) and the Anthropic API.

- The master prompt lives in `content/system-prompt.md` and is sent as the system prompt on every request (`src/app/api/chat/route.ts`).
- Access is gated behind a single shared password (`ACCESS_PASSWORD`) — good enough for sharing with a few residents, not a full auth system.
- Nothing is persisted server-side: each browser tab keeps its own conversation in memory. Ask the app for a **Portable Learner Record** at the end of a session and save it yourself to resume later (per the prompt's own design).

## Local development

```bash
npm install
cp .env.example .env.local   # then fill in the three values below
npm run dev
```

Open http://localhost:3000 — you'll be asked for `ACCESS_PASSWORD` before the chat loads.

### Environment variables

| Variable | Purpose |
| --- | --- |
| `ANTHROPIC_API_KEY` | Server-side key used to call Claude. Get one at [console.anthropic.com](https://console.anthropic.com/settings/keys). Never exposed to the browser. |
| `ACCESS_PASSWORD` | Shared password required to use the app. Share it with residents out of band (Slack/email), not in the repo. |
| `SESSION_SECRET` | Random string used to sign the login cookie. Generate with `openssl rand -hex 32`. |

## Deploying to Vercel

1. Push this repo to GitHub (already done if you're reading this on the `claude/ai-tutor-internal-medicine-20acga` branch).
2. In the [Vercel dashboard](https://vercel.com/new), import the `nbaraya/nbaraya` repo.
3. Set **Root Directory** to `ai-tutor-app` (this repo has the Next.js app in a subfolder, not at the repo root).
4. Add the three environment variables above under **Settings → Environment Variables**.
5. Deploy. Vercel gives you a public URL (e.g. `https://ai-tutor-app.vercel.app`) — share that link plus the access password with the residents you want using it.

To redeploy after future edits, just push to the branch Vercel is tracking (or merge to `main` and point Vercel at that branch).

## Notes on the design

- The system prompt is read from `content/system-prompt.md` at request time (see `src/lib/systemPrompt.ts`). `next.config.ts` explicitly traces that file into the `/api/chat` serverless function so it's included in the Vercel build output.
- Auth is a single shared password, not per-user accounts. If you outgrow that (want to know *which* resident is using it, revoke one person's access, etc.), swap `src/lib/auth.ts` and `proxy.ts`/`src/proxy.ts` for real per-user auth (e.g. NextAuth) — the rest of the app doesn't need to change.
- Chat history lives only in the browser tab's React state and is sent back to `/api/chat` on every turn. Closing the tab loses it — that's why the prompt design leans on the learner saving the Portable Learner Record between sessions.
