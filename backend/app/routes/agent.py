import json
from typing import AsyncIterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..models.page import Page
from ..models.resume import ParsedResume, Project
from ..ratelimit import rate_limit
from ..services.agent_service import run_build, run_edit

router = APIRouter(prefix="/api/agent", dependencies=[Depends(rate_limit(20))])

SSE_HEADERS = {"Cache-Control": "no-cache, no-transform", "Connection": "keep-alive", "X-Accel-Buffering": "no"}


# Server-Sent Events over POST (the browser reads the stream with fetch).
async def _sse(events: AsyncIterator[dict]) -> AsyncIterator[str]:
    async for event in events:
        yield f"data: {json.dumps(event)}\n\n"


class BuildBody(BaseModel):
    resume: ParsedResume
    githubProjects: list[Project] | None = None
    photoUrl: str | None = None


class EditBody(BaseModel):
    page: Page
    instruction: str = Field(min_length=1, max_length=1000)


@router.post("/build")
async def build(body: BuildBody):
    extra = [p.model_dump() for p in (body.githubProjects or [])]
    return StreamingResponse(_sse(run_build(body.resume, extra, body.photoUrl)), media_type="text/event-stream", headers=SSE_HEADERS)


@router.post("/edit")
async def edit(body: EditBody):
    from ..services.block_schema import sanitize_page

    page = sanitize_page(body.page.model_dump())
    return StreamingResponse(_sse(run_edit(page, body.instruction)), media_type="text/event-stream", headers=SSE_HEADERS)
