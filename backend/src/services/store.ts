import { promises as fs } from 'node:fs';
import path from 'node:path';
import { config } from '../config.js';
import type { Page } from '../types/page.js';
import type { ParsedResume } from '../types/resume.js';
import { emptyPage } from './pageOps.js';

export interface PortfolioRecord {
  id: string;
  page: Page;
  resume: ParsedResume | null;
  slug: string | null;
  createdAt: string;
  updatedAt: string;
  publishedAt: string | null;
}

export interface AnalyticsEvent {
  slug: string;
  type: 'view' | 'click';
  target: string;
  referrer: string;
  ts: string;
}

interface Db {
  portfolios: Record<string, PortfolioRecord>;
  events: AnalyticsEvent[];
}

// File-backed JSON store so the MVP runs with zero setup.
// Swap this module for Postgres (Prisma/Drizzle) when you add accounts; the interface stays the same.
const file = path.join(config.dataDir, 'db.json');
let cache: Db | null = null;
let queue: Promise<void> = Promise.resolve();

async function load(): Promise<Db> {
  if (cache) return cache;
  try {
    cache = JSON.parse(await fs.readFile(file, 'utf8')) as Db;
  } catch {
    cache = { portfolios: {}, events: [] };
  }
  return cache;
}

function persist(): Promise<void> {
  queue = queue.then(async () => {
    await fs.mkdir(config.dataDir, { recursive: true });
    await fs.writeFile(file, JSON.stringify(cache, null, 2));
  });
  return queue;
}

export const store = {
  async create(resume: ParsedResume | null): Promise<PortfolioRecord> {
    const db = await load();
    const now = new Date().toISOString();
    const rec: PortfolioRecord = {
      id: crypto.randomUUID(),
      page: emptyPage(),
      resume,
      slug: null,
      createdAt: now,
      updatedAt: now,
      publishedAt: null,
    };
    db.portfolios[rec.id] = rec;
    await persist();
    return rec;
  },
  async get(id: string) {
    return (await load()).portfolios[id] ?? null;
  },
  async savePage(id: string, page: Page) {
    const db = await load();
    const rec = db.portfolios[id];
    if (!rec) return null;
    rec.page = page;
    rec.updatedAt = new Date().toISOString();
    await persist();
    return rec;
  },
  async setPublished(id: string, slug: string) {
    const db = await load();
    const rec = db.portfolios[id];
    if (!rec) return null;
    rec.slug = slug;
    rec.publishedAt = new Date().toISOString();
    await persist();
    return rec;
  },
  async slugTaken(slug: string) {
    return Object.values((await load()).portfolios).some((p) => p.slug === slug);
  },
  async findBySlug(slug: string) {
    return Object.values((await load()).portfolios).find((p) => p.slug === slug) ?? null;
  },
  async addEvent(e: AnalyticsEvent) {
    const db = await load();
    db.events.push(e);
    if (db.events.length > 50000) db.events.splice(0, db.events.length - 50000);
    await persist();
  },
  async eventsForSlug(slug: string) {
    return (await load()).events.filter((e) => e.slug === slug);
  },
};
