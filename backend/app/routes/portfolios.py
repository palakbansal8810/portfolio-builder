import re
import unicodedata
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from fastapi import APIRouter, File, UploadFile
from pydantic import BaseModel

from ..config import config
from ..errors import HttpError
from ..models.resume import ParsedResume
from ..services.block_schema import sanitize_page
from ..services.renderer import render_portfolio_html
from ..services.store import store

router = APIRouter(prefix="/api/portfolios")


class CreateBody(BaseModel):
    resume: ParsedResume | None = None


@router.post("", status_code=201)
async def create(body: CreateBody):
    rec = await store.create(body.resume.model_dump() if body.resume else None)
    return {"id": rec["id"]}


_IMG_EXT = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif"}


@router.post("/photo")
async def upload_photo(file: UploadFile = File(...)):
    ext = _IMG_EXT.get((file.content_type or "").lower())
    if not ext:
        raise HttpError(400, "Please upload a PNG, JPG, WEBP, or GIF image.")
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HttpError(400, "Image must be under 5 MB.")
    up_dir = config.published_dir / "_uploads"
    up_dir.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex[:12]}.{ext}"
    (up_dir / name).write_bytes(data)
    return {"url": f"{config.public_base_url}/p/_uploads/{name}"}


@router.post("/preview")
async def preview(body: dict):
    page = sanitize_page(body.get("page"))
    return {"html": render_portfolio_html(page, None)}


@router.get("/{id}")
async def get_one(id: str):
    rec = await store.get(id)
    if not rec:
        raise HttpError(404, "Portfolio not found.")
    return rec


@router.put("/{id}")
async def save(id: str, body: dict):
    page = sanitize_page(body.get("page"))
    rec = await store.save_page(id, page)
    if not rec:
        raise HttpError(404, "Portfolio not found.")
    return {"updatedAt": rec["updatedAt"]}


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:30].strip("-")
    return s or "portfolio"


@router.post("/{id}/publish")
async def publish(id: str):
    rec = await store.get(id)
    if not rec:
        raise HttpError(404, "Portfolio not found.")
    if not rec["page"]["blocks"]:
        raise HttpError(400, "Add at least one section before publishing.")

    slug = rec["slug"]
    if not slug:
        hero = next((b for b in rec["page"]["blocks"] if b["type"] == "hero"), None)
        base = slugify((hero or {}).get("data", {}).get("name", "") or "")
        slug = base
        while await store.slug_taken(slug):
            slug = f"{base}-{uuid.uuid4().hex[:4]}"

    html = render_portfolio_html(rec["page"], slug)
    out_dir = config.published_dir / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(html, "utf8")
    await store.set_published(rec["id"], slug)
    return {"slug": slug, "url": f"{config.public_base_url}/p/{slug}/"}


def _tally(items: list[str]) -> list[dict]:
    counts: dict[str, int] = {}
    for k in items:
        counts[k] = counts.get(k, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:8]
    return [{"label": label, "count": count} for label, count in ranked]


@router.get("/{id}/analytics")
async def analytics(id: str):
    rec = await store.get(id)
    if not rec:
        raise HttpError(404, "Portfolio not found.")
    if not rec["slug"]:
        return {"published": False, "views": 0, "clicks": [], "daily": [], "referrers": []}

    events = await store.events_for_slug(rec["slug"])
    views = [e for e in events if e["type"] == "view"]
    today = datetime.now(timezone.utc)
    days = {(today - timedelta(days=i)).strftime("%Y-%m-%d"): 0 for i in range(13, -1, -1)}
    for v in views:
        d = v["ts"][:10]
        if d in days:
            days[d] += 1

    return {
        "published": True,
        "views": len(views),
        "clicks": _tally([e["target"] for e in events if e["type"] == "click"]),
        "referrers": _tally([(urlparse(v["referrer"]).hostname or "Direct") if v["referrer"] else "Direct" for v in views]),
        "daily": [{"date": d, "count": c} for d, c in days.items()],
    }
