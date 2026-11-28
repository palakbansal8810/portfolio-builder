import { z } from 'zod';
import type { BlockType } from '../types/page.js';

const str = z.string().default('');

const schemas: Record<BlockType, z.ZodTypeAny> = {
  hero: z.object({ name: str, headline: str, location: str }),
  about: z.object({ text: str }),
  experience: z.object({
    items: z.array(z.object({ role: str, company: str, period: str, summary: str })).default([]),
  }),
  projects: z.object({
    items: z
      .array(z.object({ title: str, description: str, url: str, tags: z.array(z.string()).default([]) }))
      .default([]),
  }),
  skills: z.object({ items: z.array(z.string()).default([]) }),
  education: z.object({
    items: z.array(z.object({ school: str, degree: str, period: str })).default([]),
  }),
  contact: z.object({
    email: str,
    links: z.array(z.object({ label: str, url: str })).default([]),
  }),
};

export const BLOCK_TYPES = Object.keys(schemas) as BlockType[];
export const THEMES = ['paper', 'midnight', 'studio'] as const;

/** Coerces untrusted block data (from the LLM or the client) into a safe, complete shape. */
export function normalizeBlockData(type: BlockType, data: unknown): Record<string, any> {
  return schemas[type].parse(data ?? {}) as Record<string, any>;
}

export const pageSchema = z.object({
  theme: z.enum(THEMES),
  blocks: z
    .array(
      z.object({
        id: z.string().min(1).max(64),
        type: z.enum(BLOCK_TYPES as [BlockType, ...BlockType[]]),
        data: z.record(z.string(), z.any()),
      }),
    )
    .max(40),
});

export function sanitizePage(input: unknown) {
  const page = pageSchema.parse(input);
  return {
    theme: page.theme,
    blocks: page.blocks.map((b) => ({ ...b, data: normalizeBlockData(b.type, b.data) })),
  };
}
