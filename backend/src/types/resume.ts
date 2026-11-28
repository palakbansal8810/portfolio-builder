import { z } from 'zod';

const str = z.string().default('');

export const resumeSchema = z.object({
  name: str,
  headline: str,
  email: str,
  location: str,
  summary: str,
  experience: z
    .array(z.object({ role: str, company: str, period: str, summary: str }))
    .default([]),
  education: z.array(z.object({ school: str, degree: str, period: str })).default([]),
  skills: z.array(z.string()).default([]),
  projects: z
    .array(z.object({ title: str, description: str, url: str, tags: z.array(z.string()).default([]) }))
    .default([]),
  links: z.array(z.object({ label: str, url: str })).default([]),
});

export type ParsedResume = z.infer<typeof resumeSchema>;
export type ResumeProject = ParsedResume['projects'][number];
