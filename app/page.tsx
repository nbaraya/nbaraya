"use client";

import { useState } from "react";
import InternCard, { Intern } from "./components/InternCard";

function newIntern(): Intern {
  return {
    id: crypto.randomUUID(),
    name: "",
    email: "",
    notes: "",
    links: "",
    evaluation: "",
    status: "idle",
  };
}

export default function Home() {
  const [interns, setInterns] = useState<Intern[]>([newIntern()]);

  function updateIntern(id: string, patch: Partial<Intern>) {
    setInterns((prev) => prev.map((i) => (i.id === id ? { ...i, ...patch } : i)));
  }

  function removeIntern(id: string) {
    setInterns((prev) => prev.filter((i) => i.id !== id));
  }

  function addIntern() {
    setInterns((prev) => [...prev, newIntern()]);
  }

  return (
    <div className="flex-1 w-full">
      <main className="mx-auto w-full max-w-3xl px-6 py-12 flex flex-col gap-8">
        <header className="flex flex-col gap-2">
          <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">
            Intern Evaluation Generator
          </h1>
          <p className="text-sm text-zinc-500 dark:text-zinc-400">
            Add each intern, describe their work (and optionally paste links to it), and generate
            an AI-written evaluation you can edit and email directly to them.
          </p>
          <p className="text-xs text-zinc-400 dark:text-zinc-500">
            Nothing here is saved — this list resets when you close or refresh the page.
          </p>
        </header>

        <div className="flex flex-col gap-6">
          {interns.map((intern) => (
            <InternCard
              key={intern.id}
              intern={intern}
              onChange={updateIntern}
              onRemove={removeIntern}
            />
          ))}
        </div>

        <button
          onClick={addIntern}
          className="self-start rounded-md border border-dashed border-zinc-300 dark:border-zinc-700 text-sm font-medium px-4 py-2 text-zinc-600 dark:text-zinc-300 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors"
        >
          + Add another intern
        </button>
      </main>
    </div>
  );
}
