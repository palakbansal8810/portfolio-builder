import type { Block, BlockType, PageOp } from '../types/page.js';
import type { ParsedResume, ResumeProject } from '../types/resume.js';
import { normalizeBlockData } from './blockSchema.js';

export interface StepEmitter {
  narrate: (text: string) => void;
  op: (op: PageOp) => Promise<void>;
  aborted: () => boolean;
}

const id = () => crypto.randomUUID().slice(0, 8);
const block = (type: BlockType, data: unknown): Block => ({ id: id(), type, data: normalizeBlockData(type, data) });

/** Scripted build used when no GROQ_API_KEY is set. Same events as the real agent. */
export async function runFallbackBuild(resume: ParsedResume, extra: ResumeProject[], e: StepEmitter) {
  const steps: Array<[string, () => PageOp | null]> = [
    ['Choosing a theme', () => ({ op: 'set_theme', theme: 'paper' })],
    ['Setting up your header', () => add('hero', { name: resume.name, headline: resume.headline, location: resume.location })],
    ['Adding your introduction', () => (resume.summary ? add('about', { text: resume.summary }) : null)],
    ['Laying out your experience', () => (resume.experience.length ? add('experience', { items: resume.experience }) : null)],
    [
      'Featuring your projects',
      () => {
        const items = [...resume.projects, ...extra].slice(0, 6);
        return items.length ? add('projects', { items }) : null;
      },
    ],
    ['Collecting your skills', () => (resume.skills.length ? add('skills', { items: resume.skills }) : null)],
    ['Adding education', () => (resume.education.length ? add('education', { items: resume.education }) : null)],
    ['Adding contact details', () => (resume.email || resume.links.length ? add('contact', { email: resume.email, links: resume.links }) : null)],
  ];

  for (const [text, make] of steps) {
    if (e.aborted()) return;
    const op = make();
    if (!op) continue;
    e.narrate(text);
    await e.op(op);
  }
  e.narrate('Your page is ready to edit. Demo mode is on, so add a GROQ_API_KEY to enable AI copywriting and chat edits.');
}

function add(type: BlockType, data: unknown): PageOp {
  return { op: 'add_block', block: block(type, data) };
}
