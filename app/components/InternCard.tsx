"use client";

import { useState } from "react";

export interface Intern {
  id: string;
  name: string;
  email: string;
  notes: string;
  links: string;
  evaluation: string;
  status: "idle" | "loading" | "error";
  error?: string;
}

interface InternCardProps {
  intern: Intern;
  onChange: (id: string, patch: Partial<Intern>) => void;
  onRemove: (id: string) => void;
}

const MAILTO_BODY_LIMIT = 1800;

export default function InternCard({ intern, onChange, onRemove }: InternCardProps) {
  const [copied, setCopied] = useState(false);

  async function generate() {
    onChange(intern.id, { status: "loading", error: undefined });
    try {
      const links = intern.links
        .split("\n")
        .map((l) => l.trim())
        .filter(Boolean);

      const res = await fetch("/api/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: intern.name, notes: intern.notes, links }),
      });

      const data = await res.json();

      if (!res.ok) {
        onChange(intern.id, { status: "error", error: data.error || "Something went wrong." });
        return;
      }

      onChange(intern.id, { status: "idle", evaluation: data.evaluation, error: undefined });
    } catch {
      onChange(intern.id, { status: "error", error: "Network error — please try again." });
    }
  }

  function sendEmail() {
    const subject = `Performance Evaluation — ${intern.name}`;
    const truncated = intern.evaluation.length > MAILTO_BODY_LIMIT;
    const body = truncated
      ? intern.evaluation.slice(0, MAILTO_BODY_LIMIT) +
        "\n\n[Evaluation truncated for email length — copy the full text if needed]"
      : intern.evaluation;

    const mailto = `mailto:${encodeURIComponent(intern.email)}?subject=${encodeURIComponent(
      subject
    )}&body=${encodeURIComponent(body)}`;

    window.location.href = mailto;
  }

  async function copyEvaluation() {
    try {
      await navigator.clipboard.writeText(intern.evaluation);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // clipboard API unavailable — ignore
    }
  }

  const canGenerate =
    intern.name.trim().length > 0 &&
    (intern.notes.trim().length > 0 || intern.links.trim().length > 0) &&
    intern.status !== "loading";

  return (
    <div className="rounded-xl border border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 p-5 shadow-sm flex flex-col gap-4">
      <div className="flex items-start justify-between gap-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 flex-1">
          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
              Intern name
            </label>
            <input
              type="text"
              value={intern.name}
              onChange={(e) => onChange(intern.id, { name: e.target.value })}
              placeholder="Jordan Lee"
              className="rounded-md border border-zinc-300 dark:border-zinc-700 bg-transparent px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-zinc-400"
            />
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
              Intern email
            </label>
            <input
              type="email"
              value={intern.email}
              onChange={(e) => onChange(intern.id, { email: e.target.value })}
              placeholder="jordan@example.com"
              className="rounded-md border border-zinc-300 dark:border-zinc-700 bg-transparent px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-zinc-400"
            />
          </div>
        </div>
        <button
          onClick={() => onRemove(intern.id)}
          className="text-xs text-zinc-400 hover:text-red-500 transition-colors mt-5"
          aria-label="Remove intern"
        >
          Remove
        </button>
      </div>

      <div className="flex flex-col gap-1">
        <label className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
          Notes on their work
        </label>
        <textarea
          value={intern.notes}
          onChange={(e) => onChange(intern.id, { notes: e.target.value })}
          placeholder="What did they work on? What went well? Any challenges?"
          rows={4}
          className="rounded-md border border-zinc-300 dark:border-zinc-700 bg-transparent px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-zinc-400 resize-y"
        />
      </div>

      <div className="flex flex-col gap-1">
        <label className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
          Links to their work (optional, one per line — GitHub PRs, docs, articles, etc.)
        </label>
        <textarea
          value={intern.links}
          onChange={(e) => onChange(intern.id, { links: e.target.value })}
          placeholder={"https://github.com/org/repo/pull/123\nhttps://docs.google.com/..."}
          rows={2}
          className="rounded-md border border-zinc-300 dark:border-zinc-700 bg-transparent px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-zinc-400 resize-y"
        />
      </div>

      <div className="flex items-center gap-3">
        <button
          onClick={generate}
          disabled={!canGenerate}
          className="rounded-md bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 text-sm font-medium px-4 py-2 disabled:opacity-40 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
        >
          {intern.status === "loading"
            ? "Generating…"
            : intern.evaluation
            ? "Regenerate evaluation"
            : "Generate evaluation"}
        </button>
        {intern.error && <span className="text-xs text-red-500">{intern.error}</span>}
      </div>

      {intern.evaluation && (
        <div className="flex flex-col gap-2 pt-2 border-t border-zinc-200 dark:border-zinc-800">
          <label className="text-xs font-medium text-zinc-500 dark:text-zinc-400">
            Evaluation (editable before sending)
          </label>
          <textarea
            value={intern.evaluation}
            onChange={(e) => onChange(intern.id, { evaluation: e.target.value })}
            rows={12}
            className="rounded-md border border-zinc-300 dark:border-zinc-700 bg-zinc-50 dark:bg-zinc-950 px-3 py-2 text-sm leading-relaxed focus:outline-none focus:ring-2 focus:ring-zinc-400 resize-y"
          />
          <div className="flex items-center gap-3">
            <button
              onClick={sendEmail}
              disabled={!intern.email.trim()}
              className="rounded-md border border-zinc-300 dark:border-zinc-700 text-sm font-medium px-4 py-2 disabled:opacity-40 disabled:cursor-not-allowed hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors"
            >
              Send email to intern
            </button>
            <button
              onClick={copyEvaluation}
              className="text-sm text-zinc-500 hover:text-zinc-700 dark:hover:text-zinc-300 transition-colors"
            >
              {copied ? "Copied!" : "Copy text"}
            </button>
          </div>
          {!intern.email.trim() && (
            <span className="text-xs text-zinc-400">Add an email above to enable sending.</span>
          )}
        </div>
      )}
    </div>
  );
}
