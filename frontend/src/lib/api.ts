import type { Page } from '../types/page';
import type { Analytics, GitHubProfile, LinkedInProfile, ParsedResume, ResumeProject } from '../types/resume';

export const API = `${import.meta.env.VITE_API_URL ?? ''}/api`;

async function json<T>(res: Response): Promise<T> {
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error ?? 'Request failed. Please try again.');
  return data as T;
}

export const api = {
  async parseResume(file: File) {
    const form = new FormData();
    form.append('file', file);
    return json<{ resume: ParsedResume }>(await fetch(`${API}/resume/parse`, { method: 'POST', body: form }));
  },
  async uploadPhoto(file: File) {
    const form = new FormData();
    form.append('file', file);
    return json<{ url: string }>(await fetch(`${API}/portfolios/photo`, { method: 'POST', body: form }));
  },
  async githubProjects(username: string) {
    return json<{ projects: ResumeProject[] }>(await fetch(`${API}/github/${encodeURIComponent(username)}/projects`));
  },
  async githubProfile(username: string) {
    return json<{ profile: GitHubProfile; projects: ResumeProject[] }>(
      await fetch(`${API}/github/${encodeURIComponent(username)}/profile`),
    );
  },
  async linkedinProfile(url: string) {
    return json<LinkedInProfile>(
      await fetch(`${API}/linkedin/profile?url=${encodeURIComponent(url)}`),
    );
  },
  async createPortfolio(resume: ParsedResume) {
    return json<{ id: string }>(
      await fetch(`${API}/portfolios`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resume }),
      }),
    );
  },
  async savePage(id: string, page: Page) {
    return json<{ updatedAt: string }>(
      await fetch(`${API}/portfolios/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ page }),
      }),
    );
  },
  async publish(id: string) {
    return json<{ slug: string; url: string }>(await fetch(`${API}/portfolios/${id}/publish`, { method: 'POST' }));
  },
  async analytics(id: string) {
    return json<Analytics>(await fetch(`${API}/portfolios/${id}/analytics`));
  },
  async preview(page: Page) {
    return json<{ html: string }>(
      await fetch(`${API}/portfolios/preview`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ page }),
      }),
    );
  },
};
