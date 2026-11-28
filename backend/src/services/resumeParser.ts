import mammoth from 'mammoth';
import { extractText, getDocumentProxy } from 'unpdf';
import { config, hasLlm } from '../config.js';
import { llm } from './llm.js';
import { resumeSchema, type ParsedResume } from '../types/resume.js';

export async function extractResumeText(file: { buffer: Buffer; originalname: string }): Promise<string> {
  const name = file.originalname.toLowerCase();
  if (name.endsWith('.pdf')) {
    const pdf = await getDocumentProxy(new Uint8Array(file.buffer));
    const { text } = await extractText(pdf, { mergePages: true });
    return text;
  }
  if (name.endsWith('.docx')) {
    const { value } = await mammoth.extractRawText({ buffer: file.buffer });
    return value;
  }
  return file.buffer.toString('utf8');
}

const RESUME_SYSTEM = `Extract the resume text into JSON. Reply with JSON only, no prose and no code fences.
Schema: {"name":"","headline":"","email":"","location":"","summary":"","experience":[{"role":"","company":"","period":"","summary":""}],"education":[{"school":"","degree":"","period":""}],"skills":[""],"projects":[{"title":"","description":"","url":"","tags":[""]}],"links":[{"label":"","url":""}]}
Rules: copy facts exactly, never invent anything, use "" for unknown fields, keep each experience summary to one or two sentences, and put GitHub/LinkedIn/website URLs in links.`;

export async function structureResume(text: string): Promise<ParsedResume> {
  const clean = text.replace(/\u0000/g, '').trim();
  if (clean.length < 20) throw new Error('No readable text found in that file. Try a text-based PDF or a DOCX.');
  if (!hasLlm) return heuristicParse(clean);

  const request = {
    model: config.llmModel,
    temperature: 0,
    max_completion_tokens: 4096,
    messages: [
      { role: 'system' as const, content: RESUME_SYSTEM },
      { role: 'user' as const, content: clean.slice(0, 30000) },
    ],
  };
  let raw = '';
  try {
    // JSON mode keeps the output parseable; fall back to a plain request if the model rejects it.
    const res = await llm.chat.completions.create({ ...request, response_format: { type: 'json_object' } });
    raw = res.choices[0]?.message?.content ?? '';
  } catch {
    const res = await llm.chat.completions.create(request);
    raw = res.choices[0]?.message?.content ?? '';
  }
  const start = raw.indexOf('{');
  const end = raw.lastIndexOf('}');
  if (start < 0 || end < start) throw new Error('Could not read the resume structure. Please try again.');
  return resumeSchema.parse(JSON.parse(raw.slice(start, end + 1)));
}

// --- Demo-mode parser: rough, rule-based. The LLM parser is far better. ---
const HEADINGS: Record<string, RegExp> = {
  summary: /^(summary|about|profile|objective)$/i,
  experience: /^(experience|work experience|employment|work history)$/i,
  education: /^education$/i,
  skills: /^(skills|technical skills|technologies)$/i,
  projects: /^projects?$/i,
};

function heuristicParse(text: string): ParsedResume {
  const lines = text.split(/\r?\n/).map((l) => l.trim());
  const sections: Record<string, string[]> = {};
  let current = 'top';
  for (const line of lines) {
    const key = Object.keys(HEADINGS).find((k) => HEADINGS[k].test(line.replace(/[:\s]+$/, '')));
    if (key) current = key;
    else (sections[current] ??= []).push(line);
  }
  const groups = (ls: string[] = []) =>
    ls.join('\n').split(/\n{2,}/).map((g) => g.split('\n').filter(Boolean)).filter((g) => g.length);
  const top = (sections.top ?? []).filter(Boolean);

  return resumeSchema.parse({
    name: top[0] ?? '',
    headline: top[1] && !top[1].includes('@') ? top[1] : '',
    email: text.match(/[\w.+-]+@[\w-]+\.[\w.-]+/)?.[0] ?? '',
    summary: (sections.summary ?? []).filter(Boolean).join(' '),
    experience: groups(sections.experience).map((g) => ({
      role: g[0],
      company: '',
      period: g.find((l) => /\d{4}/.test(l)) ?? '',
      summary: g.slice(1).filter((l) => !/\d{4}/.test(l)).join(' '),
    })),
    education: groups(sections.education).map((g) => ({ school: g[0], degree: g[1] ?? '', period: g.find((l) => /\d{4}/.test(l)) ?? '' })),
    skills: (sections.skills ?? []).join(',').split(/[,•|;]/).map((s) => s.trim()).filter(Boolean).slice(0, 30),
    projects: groups(sections.projects).map((g) => ({ title: g[0], description: g.slice(1).join(' ') })),
    links: [...text.matchAll(/https?:\/\/[^\s)]+/g)].slice(0, 5).map((m) => ({ label: new URL(m[0]).hostname.replace('www.', ''), url: m[0] })),
  });
}
