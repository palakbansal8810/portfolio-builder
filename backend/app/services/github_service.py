import asyncio
import re
import time
from datetime import datetime

import httpx

from ..config import config
from ..errors import HttpError


def _recency(pushed_at: str) -> float:
    try:
        ts = datetime.fromisoformat(pushed_at.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0
    months = (time.time() - ts) / (60 * 60 * 24 * 30)
    return max(0.0, 10 - months)


async def fetch_github_projects(username: str, limit: int = 8) -> list[dict]:
    """Public repos only. Picks the strongest non-fork repos so the agent has real proof to work with."""
    if not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", username):
        raise HttpError(400, "That does not look like a GitHub username.")

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "portfolio-builder"}
    if config.github_token:
        headers["Authorization"] = f"Bearer {config.github_token}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            res = await client.get(
                f"https://api.github.com/users/{username}/repos", params={"per_page": 100, "sort": "pushed"}, headers=headers
            )
    except httpx.HTTPError:
        raise HttpError(502, "GitHub did not respond. Try again in a moment.")

    if res.status_code == 404:
        raise HttpError(404, f'No GitHub user named "{username}".')
    if res.status_code == 403:
        raise HttpError(429, "GitHub rate limit reached. Add a GITHUB_TOKEN on the server or try again later.")
    if res.status_code != 200:
        raise HttpError(502, "GitHub did not respond. Try again in a moment.")

    repos = [r for r in res.json() if not r.get("fork") and not r.get("archived")]
    scored = sorted(
        repos,
        key=lambda r: (r.get("stargazers_count", 0) * 3 + (5 if r.get("description") else 0) + _recency(r.get("pushed_at", ""))),
        reverse=True,
    )[:limit]

    out = []
    for r in scored:
        homepage = r.get("homepage") or ""
        tags = [t for t in [r.get("language"), *(r.get("topics") or [])[:3]] if t]
        out.append(
            {
                "title": r["name"],
                "description": r.get("description") or "",
                "url": homepage if homepage.startswith("http") else r["html_url"],
                "tags": tags,
            }
        )
    return out


async def fetch_github_profile(username: str, limit: int = 8) -> dict:
    """Fetches public GitHub profile metadata + top repositories."""
    if not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", username):
        raise HttpError(400, "That does not look like a GitHub username.")

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "portfolio-builder"}
    if config.github_token:
        headers["Authorization"] = f"Bearer {config.github_token}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            user_res, repos_res = await asyncio.gather(
                client.get(f"https://api.github.com/users/{username}", headers=headers),
                client.get(f"https://api.github.com/users/{username}/repos", params={"per_page": 100, "sort": "pushed"}, headers=headers),
            )
    except httpx.HTTPError:
        raise HttpError(502, "GitHub did not respond. Try again in a moment.")

    if user_res.status_code == 404 or repos_res.status_code == 404:
        raise HttpError(404, f'No GitHub user named "{username}".')
    if user_res.status_code == 403 or repos_res.status_code == 403:
        raise HttpError(429, "GitHub rate limit reached. Add a GITHUB_TOKEN on the server or try again later.")
    if user_res.status_code != 200 or repos_res.status_code != 200:
        raise HttpError(502, "GitHub did not respond. Try again in a moment.")

    u = user_res.json()
    repos = [r for r in repos_res.json() if not r.get("fork") and not r.get("archived")]
    scored = sorted(
        repos,
        key=lambda r: (r.get("stargazers_count", 0) * 3 + (5 if r.get("description") else 0) + _recency(r.get("pushed_at", ""))),
        reverse=True,
    )[:limit]

    projects = []
    for r in scored:
        homepage = r.get("homepage") or ""
        tags = [t for t in [r.get("language"), *(r.get("topics") or [])[:3]] if t]
        projects.append(
            {
                "title": r["name"],
                "description": r.get("description") or "",
                "url": homepage if homepage.startswith("http") else r["html_url"],
                "tags": tags,
            }
        )

    return {
        "profile": {
            "username": u.get("login") or username,
            "name": u.get("name") or "",
            "bio": u.get("bio") or "",
            "location": u.get("location") or "",
            "blog": u.get("blog") or "",
            "avatar_url": u.get("avatar_url") or "",
            "html_url": u.get("html_url") or f"https://github.com/{username}",
            "public_repos": u.get("public_repos") or 0,
            "followers": u.get("followers") or 0,
        },
        "projects": projects,
    }
