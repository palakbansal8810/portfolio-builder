import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field, field_validator

from ..ratelimit import rate_limit
from ..services.store import store

router = APIRouter(prefix="/api/analytics", dependencies=[Depends(rate_limit(120))])


# Privacy-friendly: no cookies, no IP addresses, no fingerprinting. Only slug, event type, link label and referrer.
class EventBody(BaseModel):
    slug: str
    type: str
    target: str = Field(default="", max_length=200)
    referrer: str = Field(default="", max_length=500)

    @field_validator("slug")
    @classmethod
    def _slug(cls, v: str) -> str:
        if not re.fullmatch(r"[a-z0-9-]{1,40}", v):
            raise ValueError("bad slug")
        return v

    @field_validator("type")
    @classmethod
    def _type(cls, v: str) -> str:
        if v not in ("view", "click"):
            raise ValueError("bad type")
        return v


@router.post("/event", status_code=204)
async def event(body: EventBody):
    if await store.find_by_slug(body.slug):
        origin = ""
        try:
            p = urlparse(body.referrer) if body.referrer else None
            origin = f"{p.scheme}://{p.netloc}" if p and p.scheme and p.netloc else ""
        except ValueError:
            pass
        await store.add_event(
            {
                "slug": body.slug,
                "type": body.type,
                "target": body.target,
                "referrer": origin,
                "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            }
        )
    return Response(status_code=204)
