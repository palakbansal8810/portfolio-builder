import html
import json
import re

import httpx

from ..errors import HttpError

_LINKEDIN_RE = re.compile(r"^(?:https?://)?(?:[a-z]{2,3}\.)?linkedin\.com/in/([a-zA-Z0-9-_%]+)/?", re.I)
_HANDLE_RE = re.compile(r"^[a-zA-Z0-9-_]{2,100}$")


def normalize_linkedin_url(raw: str) -> tuple[str, str]:
    s = raw.strip()
    m = _LINKEDIN_RE.match(s)
    if m:
        handle = m.group(1)
        return handle, f"https://www.linkedin.com/in/{handle}/"
    if _HANDLE_RE.match(s):
        return s, f"https://www.linkedin.com/in/{s}/"
    raise HttpError(400, "Enter a valid LinkedIn profile URL (e.g. linkedin.com/in/username) or username.")


def _meta(text: str, prop: str) -> str:
    m = re.search(rf'<meta[^>]+(?:property|name)=["\']{re.escape(prop)}["\'][^>]+content=["\']([^"\']+)["\']', text, re.I)
    if not m:
        m = re.search(rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']{re.escape(prop)}["\']', text, re.I)
    return html.unescape(m.group(1)).strip() if m else ""


async def fetch_linkedin_profile(raw: str) -> dict:
    """Best-effort public LinkedIn profile fetch. Gracefully handles LinkedIn authwalls."""
    handle, url = normalize_linkedin_url(raw)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml",
    }
    try:
        async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
            res = await client.get(url, headers=headers)
    except httpx.HTTPError:
        return {
            "handle": handle,
            "url": url,
            "name": "",
            "headline": "",
            "summary": "",
            "location": "",
            "avatar_url": "",
            "blocked": True,
            "message": "LinkedIn could not be reached. Your profile link will still be included.",
        }

    body = res.text or ""
    if res.status_code in (403, 999) or "authwall" in str(res.url).lower() or "signin" in str(res.url).lower():
        return {
            "handle": handle,
            "url": url,
            "name": "",
            "headline": "",
            "summary": "",
            "location": "",
            "avatar_url": "",
            "blocked": True,
            "message": "LinkedIn gated public scraping (authwall). Your profile link is saved; upload a LinkedIn PDF for full details.",
        }

    name, headline, summary, location, avatar = "", "", "", "", ""

    for ld in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', body, re.S | re.I):
        try:
            data = json.loads(ld)
        except ValueError:
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            if isinstance(item, dict) and item.get("@type") == "Person":
                name = item.get("name") or name
                headline = item.get("jobTitle") or headline
                summary = item.get("description") or summary
                addr = item.get("address")
                if isinstance(addr, dict):
                    location = addr.get("addressLocality") or location
                img = item.get("image")
                if isinstance(img, dict):
                    avatar = img.get("contentUrl") or avatar
                elif isinstance(img, str):
                    avatar = img

    og_title = _meta(body, "og:title")
    og_desc = _meta(body, "og:description") or _meta(body, "description")
    og_img = _meta(body, "og:image")
    if not name and og_title:
        name = re.sub(r"\s*[-|]\s*LinkedIn.*$", "", og_title, flags=re.I).strip()
        if " - " in name:
            parts = [p.strip() for p in name.split(" - ", 1)]
            name = parts[0]
            headline = headline or parts[1]
    if not summary and og_desc:
        summary = og_desc
    if not avatar and og_img and "static.licdn.com" not in og_img:
        avatar = og_img

    return {
        "handle": handle,
        "url": url,
        "name": name,
        "headline": headline,
        "summary": summary,
        "location": location,
        "avatar_url": avatar,
        "blocked": not bool(name or summary or headline),
        "message": "" if (name or summary or headline) else "Limited public metadata from LinkedIn. Your profile link is saved.",
    }
