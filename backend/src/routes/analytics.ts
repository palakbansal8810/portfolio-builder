import { Router } from 'express';
import rateLimit from 'express-rate-limit';
import { z } from 'zod';
import { asyncHandler } from '../middleware/error.js';
import { store } from '../services/store.js';

export const analyticsRouter = Router();
analyticsRouter.use(rateLimit({ windowMs: 60_000, limit: 120, standardHeaders: true, legacyHeaders: false }));

// Privacy-friendly: no cookies, no IP addresses, no fingerprinting. Only slug, event type, link label and referrer.
const body = z.object({
  slug: z.string().regex(/^[a-z0-9-]{1,40}$/),
  type: z.enum(['view', 'click']),
  target: z.string().max(200).default(''),
  referrer: z.string().max(500).default(''),
});

analyticsRouter.post(
  '/event',
  asyncHandler(async (req, res) => {
    const e = body.parse(req.body);
    if (!(await store.findBySlug(e.slug))) return res.status(204).end();
    let referrer = '';
    try {
      referrer = e.referrer ? new URL(e.referrer).origin : '';
    } catch {}
    await store.addEvent({ ...e, referrer, ts: new Date().toISOString() });
    res.status(204).end();
  }),
);
