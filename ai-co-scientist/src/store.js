// Projects are plain JSON files on disk, so a scientist can open, back up or delete one directly.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { EventEmitter } from 'node:events';

const ID = /^[a-z0-9]{12}$/;
const MAX_EVENTS = 1500;

export class Store extends EventEmitter {
  constructor(dir) {
    super();
    this.setMaxListeners(0);
    this.dir = path.join(dir, 'projects');
    fs.mkdirSync(this.dir, { recursive: true });
    this.projects = new Map();
    for (const id of fs.readdirSync(this.dir)) {
      const file = path.join(this.dir, id, 'project.json');
      if (!ID.test(id) || !fs.existsSync(file)) continue;
      const p = JSON.parse(fs.readFileSync(file, 'utf8'));
      if (p.busy) {
        // The server stopped mid-job. Finished stages are saved, so the run can pick up from there.
        p.busy = null;
        p.error = { message: 'The server stopped while this was running. Finished steps are saved; resume to continue.', retry: p.lastJob || null };
      }
      this.projects.set(id, p);
    }
  }

  create({ question, budget, demo }) {
    const id = crypto.randomBytes(6).toString('hex');
    const p = {
      id, question, title: question.length > 90 ? `${question.slice(0, 87)}...` : question,
      createdAt: now(), updatedAt: now(), demo: Boolean(demo),
      phase: 'ideas', busy: null, error: null, lastJob: null,
      messages: [], ideas: [], selectedIdea: null,
      plan: null, planHistory: [],
      library: {}, files: [], stages: {}, versions: [], signoff: null,
      events: [], usage: { usd: 0, input: 0, output: 0, calls: 0 }, budget,
    };
    fs.mkdirSync(this.filesDir(id), { recursive: true });
    this.projects.set(id, p);
    this.save(p);
    return p;
  }

  get(id) { return this.projects.get(id); }
  list() { return [...this.projects.values()].sort((a, b) => b.updatedAt.localeCompare(a.updatedAt)); }
  projectDir(id) { return path.join(this.dir, id); }
  filesDir(id) { return path.join(this.dir, id, 'files'); }
  filePath(p, file) { return path.join(this.filesDir(p.id), file.stored); }

  save(p) {
    if (!this.projects.has(p.id)) return; // deleted while a job was winding down
    p.updatedAt = now();
    const file = path.join(this.projectDir(p.id), 'project.json');
    fs.writeFileSync(`${file}.tmp`, JSON.stringify(p, null, 1));
    fs.renameSync(`${file}.tmp`, file);
    this.emit(p.id, { type: 'changed' });
  }

  log(p, agent, text, detail) {
    p.events.push({ at: now(), agent, text, ...(detail ? { detail } : {}) });
    if (p.events.length > MAX_EVENTS) p.events.splice(0, p.events.length - MAX_EVENTS);
    this.save(p);
  }

  addFile(p, { name, buffer, origin, source, description }) {
    const id = `D${p.files.reduce((m, f) => Math.max(m, Number(f.id.slice(1))), 0) + 1}`;
    const safe = path.basename(name).replace(/[^\w.\-]+/g, '_').replace(/^\.+/, '').slice(-100) || 'file';
    const stored = `${id}_${safe}`;
    fs.writeFileSync(path.join(this.filesDir(p.id), stored), buffer);
    const file = {
      id, name: safe, stored, bytes: buffer.length, origin, source: source || null, description: description || '',
      sha256: crypto.createHash('sha256').update(buffer).digest('hex'), at: now(),
    };
    p.files.push(file);
    this.save(p);
    return file;
  }

  removeFile(p, id) {
    const i = p.files.findIndex((f) => f.id === id);
    if (i < 0) return false;
    fs.rmSync(this.filePath(p, p.files[i]), { force: true });
    p.files.splice(i, 1);
    this.save(p);
    return true;
  }

  delete(id) {
    if (!this.projects.delete(id)) return false;
    fs.rmSync(this.projectDir(id), { recursive: true, force: true });
    return true;
  }
}

export const now = () => new Date().toISOString();
