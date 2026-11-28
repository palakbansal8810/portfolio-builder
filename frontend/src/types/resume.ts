export interface ResumeProject {
  title: string;
  description: string;
  url: string;
  tags: string[];
}

export interface ParsedResume {
  name: string;
  headline: string;
  email: string;
  location: string;
  summary: string;
  experience: { role: string; company: string; period: string; summary: string }[];
  education: { school: string; degree: string; period: string }[];
  skills: string[];
  projects: ResumeProject[];
  links: { label: string; url: string }[];
}

export interface GitHubProfile {
  username: string;
  name: string;
  bio: string;
  location: string;
  blog: string;
  avatar_url: string;
  html_url: string;
  public_repos: number;
  followers: number;
}

export interface LinkedInProfile {
  handle: string;
  url: string;
  name: string;
  headline: string;
  summary: string;
  location: string;
  avatar_url: string;
  blocked: boolean;
  message: string;
}

export interface Analytics {
  published: boolean;
  views: number;
  clicks: { label: string; count: number }[];
  referrers: { label: string; count: number }[];
  daily: { date: string; count: number }[];
}
