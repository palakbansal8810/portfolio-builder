import { promises as fs } from 'node:fs';
import path from 'node:path';
import { Router } from 'express';
import { z } from 'zod';
import { config } from '../config.js';
import { asyncHandler, HttpError } from '../middleware/error.js';
import { sanitizePage } from '../services/blockSchema.js';
import { renderPortfolioHtml } from '../services/renderer.js';
import { store } from '../services/store.js';
import { resumeSchema } from '../types/resume.js';

export const portfoliosRouter = Router();

portfoliosRouter.post(
  '/',
  asyncHandler(async (req, res) => {
    const { resume } = z.object({ resume: resumeSchema.nullable().default(null) }).parse(req.body);
    const rec = await store.create(resume);
    res.status(201).json({ id: rec.id });
  }),
);

portfoliosRouter.get(
  '/:id',
  asyncHandler(async (req, res) => {
    const rec = await store.get(String(req.params.id));
    if (!rec) throw new HttpError(404, 'Portfolio not found.');
    res.json(rec);
  }),
);

portfoliosRouter.put(
  '/:id',
  asyncHandler(async (req, res) => {
    const page = sanitizePage(req.body?.page);
    const rec = await store.savePage(String(req.params.id), page);
    if (!rec) throw new HttpError(404, 'Portfolio not found.');
    res.json({ updatedAt: rec.updatedAt });
  }),
);

const slugify = (s: string) =>
  s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30) || 'portfolio';

portfoliosRouter.post(
  '/:id/publish',
  asyncHandler(async (req, res) => {
    const rec = await store.get(String(req.params.id));
    if (!rec) throw new HttpError(404, 'Portfolio not found.');
    if (rec.page.blocks.length === 0) throw new HttpError(400, 'Add at least one section before publishing.');

    let slug = rec.slug;
    if (!slug) {
      const base = slugify(rec.page.blocks.find((b) => b.type === 'hero')?.data.name ?? '');
      slug = base;
      while (await store.slugTaken(slug)) slug = `${base}-${crypto.randomUUID().slice(0, 4)}`;
    }

    const html = renderPortfolioHtml(rec.page, slug);
    const dir = path.join(config.publishedDir, slug);
    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(path.join(dir, 'index.html'), html);
    await store.setPublished(rec.id, slug);

    res.json({ slug, url: `${config.publicBaseUrl}/p/${slug}/` });
  }),
);

portfoliosRouter.get(
  '/:id/analytics',
  asyncHandler(async (req, res) => {
    const rec = await store.get(String(req.params.id));
    if (!rec) throw new HttpError(404, 'Portfolio not found.');
    if (!rec.slug) return res.json({ published: false, views: 0, clicks: [], daily: [], referrers: [] });

    const events = await store.eventsForSlug(rec.slug);
    const tally = (items: string[]) =>
      Object.entries(items.reduce<Record<string, number>>((m, k) => ((m[k] = (m[k] ?? 0) + 1), m), {}))
        .map(([label, count]) => ({ label, count }))
        .sort((a, b) => b.count - a.count)
        .slice(0, 8);

    const views = events.filter((e) => e.type === 'view');
    const days: Record<string, number> = {};
    for (let i = 13; i >= 0; i--) days[new Date(Date.now() - i * 864e5).toISOString().slice(0, 10)] = 0;
    for (const v of views) if (v.ts.slice(0, 10) in days) days[v.ts.slice(0, 10)]++;

    res.json({
      published: true,
      views: views.length,
      clicks: tally(events.filter((e) => e.type === 'click').map((e) => e.target)),
      referrers: tally(views.map((v) => (v.referrer ? new URL(v.referrer).hostname : 'Direct')).filter(Boolean)),
      daily: Object.entries(days).map(([date, count]) => ({ date, count })),
    });
  }),
);
