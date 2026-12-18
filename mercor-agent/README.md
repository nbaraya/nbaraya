# Mercor auto-apply agent

Goes through the job board on Mercor, compares each listing with **your Mercor profile**, and
submits every application that fits **when one tap submits it**. It skips anything that needs an
AI interview, an assessment, extra questions or a file upload, and logs everything it does.

It runs on your computer, in a visible Chrome window signed in as you.

## One-time setup

You need [Node.js 20+](https://nodejs.org).

```bash
cd mercor-agent
```

```bash
npm run setup
```

To match jobs using your expertise (recommended), give it Claude API access:

```bash
ant auth login   # or: export ANTHROPIC_API_KEY=...
```

Without one, it falls back to keyword matching, which is much less accurate.

Sign in to Mercor once (the session is saved in `browser-profile/`):

```bash
npm run login
```

Save your profile text. Open your Mercor profile page in the window when asked, then press Enter.
If you also save your resume as `resume.txt` in this folder, it gets added too.

```bash
npm run profile
```

## Use it

Check what it would apply to first. Nothing is submitted:

```bash
npm run dry-run
```

Apply for real:

```bash
npm run apply
```

Options (put them after `--`, for example `npm run apply -- --max 20`):

| Option | What it does |
| --- | --- |
| `--max 20` | Stop after 20 applications this run (default 100) |
| `--threshold 50` | Be pickier. The fit score runs 0-100; default 35 is aggressive |
| `--rescore` | Re-check listings an earlier run marked as not a fit |
| `--dry-run` | Score and report only |

Run it again any time: it remembers what it already handled (`data/state.json`) and only looks
at new listings.

## What you get

- `data/log.csv`: every listing, its status, fit score and the reason
- `data/screenshots/`: a screenshot whenever the result needs a human look

| Status | Meaning |
| --- | --- |
| `applied` | Submitted with one tap |
| `needs_more_steps` | Apply led to an interview, assessment or form, so it backed out |
| `unclear` | It clicked Apply but saw no confirmation. Check the screenshot |
| `not_a_fit` | Scored below the threshold |
| `already_applied` / `no_apply_button` | Skipped |

## If it finds no listings

Mercor's page layout may differ from what the script expects. Run:

```bash
npm run discover
```

and share the `data/discover/` folder (screenshots, links found, page dump). It shows how to
adjust the selectors in `apply.mjs`. If your job board isn't at `https://work.mercor.com/explore`,
set `MERCOR_EXPLORE_URL` (and `MERCOR_PROFILE_URL` for the profile page).

## Notes

- Automated applying may go against Mercor's terms of service and could get your account
  flagged. The script waits 4-9 seconds between applications and stops at `--max`, but use it at
  your own risk.
- Fit scoring calls Claude Opus 5.5 once per listing at low effort, with your profile cached
  (roughly a cent or two each). If Claude declines a request, it automatically retries on a
  fallback model (server-side fallback).
