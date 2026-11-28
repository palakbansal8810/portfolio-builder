"""File-backed JSON store so the MVP runs with zero setup.
Swap this module for Postgres (SQLAlchemy/Prisma) when you add accounts; the interface stays the same."""
import asyncio
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from ..config import config
from .page_ops import empty_page

_file = config.data_dir / "db.json"
_lock = asyncio.Lock()
_cache: dict[str, Any] | None = None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _load() -> dict[str, Any]:
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(_file.read_text("utf8"))
        except (OSError, ValueError):
            _cache = {"portfolios": {}, "events": []}
    return _cache


def _persist() -> None:
    config.data_dir.mkdir(parents=True, exist_ok=True)
    tmp = _file.with_suffix(".tmp")
    tmp.write_text(json.dumps(_cache, indent=2), "utf8")
    tmp.replace(_file)


class Store:
    async def create(self, resume: dict | None) -> dict:
        async with _lock:
            db = _load()
            now = _now()
            rec = {
                "id": str(uuid.uuid4()),
                "page": empty_page(),
                "resume": resume,
                "slug": None,
                "createdAt": now,
                "updatedAt": now,
                "publishedAt": None,
            }
            db["portfolios"][rec["id"]] = rec
            _persist()
            return rec

    async def get(self, id_: str) -> dict | None:
        async with _lock:
            return _load()["portfolios"].get(id_)

    async def save_page(self, id_: str, page: dict) -> dict | None:
        async with _lock:
            rec = _load()["portfolios"].get(id_)
            if not rec:
                return None
            rec["page"] = page
            rec["updatedAt"] = _now()
            _persist()
            return rec

    async def set_published(self, id_: str, slug: str) -> dict | None:
        async with _lock:
            rec = _load()["portfolios"].get(id_)
            if not rec:
                return None
            rec["slug"] = slug
            rec["publishedAt"] = _now()
            _persist()
            return rec

    async def slug_taken(self, slug: str) -> bool:
        async with _lock:
            return any(p.get("slug") == slug for p in _load()["portfolios"].values())

    async def find_by_slug(self, slug: str) -> dict | None:
        async with _lock:
            return next((p for p in _load()["portfolios"].values() if p.get("slug") == slug), None)

    async def add_event(self, event: dict) -> None:
        async with _lock:
            db = _load()
            db["events"].append(event)
            if len(db["events"]) > 50000:
                del db["events"][: len(db["events"]) - 50000]
            _persist()

    async def events_for_slug(self, slug: str) -> list[dict]:
        async with _lock:
            return [e for e in _load()["events"] if e["slug"] == slug]


store = Store()
