import { config } from '../config.js';
import { HttpError } from '../middleware/error.js';
import type { ResumeProject } from '../types/resume.js';

interface Repo {
  name: string;
  description: string | null;
  html_url: string;
  homepage: string | null;
  language: string | null;
  topics?: string[];
  stargazers_count: number;
  fork: boolean;
  archived: boolean;
  pushed_at: string;
}

/** Public repos only. Picks the strongest non-fork repos so the agent has real proof to work with. */
export async function fetchGithubProjects(username: string, limit = 8): Promise<ResumeProject[]> {
  if (!/^[a-zA-Z0-9-]{1,39}$/.test(username)) throw new HttpError(400, 'That does not look like a GitHub username.');

  const res = await fetch(`https://api.github.com/users/${username}/repos?per_page=100&sort=pushed`, {
    headers: {
      Accept: 'application/vnd.github+json',
      'User-Agent': 'portfolio-builder',
      ...(config.githubToken ? { Authorization: `Bearer ${config.githubToken}` } : {}),
    },
  });
  if (res.status === 404) throw new HttpError(404, `No GitHub user named "${username}".`);
  if (res.status === 403) throw new HttpError(429, 'GitHub rate limit reached. Add a GITHUB_TOKEN on the server or try again later.');
  if (!res.ok) throw new HttpError(502, 'GitHub did not respond. Try again in a moment.');

  const repos = (await res.json()) as Repo[];
  return repos
    .filter((r) => !r.fork && !r.archived)
    .map((r) => ({ repo: r, score: r.stargazers_count * 3 + (r.description ? 5 : 0) + recency(r.pushed_at) }))
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map(({ repo: r }) => ({
      title: r.name,
      description: r.description ?? '',
      url: r.homepage?.startsWith('http') ? r.homepage : r.html_url,
      tags: [r.language, ...(r.topics ?? []).slice(0, 3)].filter((t): t is string => Boolean(t)),
    }));
}

function recency(pushedAt: string): number {
  const months = (Date.now() - new Date(pushedAt).getTime()) / (1000 * 60 * 60 * 24 * 30);
  return Math.max(0, 10 - months);
}
