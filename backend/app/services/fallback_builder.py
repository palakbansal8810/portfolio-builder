import uuid
from typing import Any, Awaitable, Callable

from ..models.resume import ParsedResume
from .block_schema import normalize_block_data


def _block(block_type: str, data: Any) -> dict:
    return {"id": uuid.uuid4().hex[:8], "type": block_type, "data": normalize_block_data(block_type, data)}


def _add(block_type: str, data: Any) -> dict:
    return {"op": "add_block", "block": _block(block_type, data)}


async def run_fallback_build(
    resume: ParsedResume,
    extra: list[dict],
    narrate: Callable[[str], None],
    emit_op: Callable[[dict], Awaitable[None]],
    photo_url: str | None = None,
) -> None:
    """Scripted build used when no GROQ_API_KEY is set. Same events as the real agent."""
    r = resume.model_dump()

    def projects():
        items = [*r["projects"], *extra][:6]
        return _add("projects", {"items": items}) if items else None

    steps: list[tuple[str, Callable[[], dict | None]]] = [
        ("Choosing a theme", lambda: {"op": "set_theme", "theme": "midnight"}),
        ("Setting up your header", lambda: _add("hero", {k: r[k] for k in ("name", "headline", "location")})),
        ("Adding your introduction", lambda: _add("about", {"text": r["summary"]}) if r["summary"] else None),
        ("Laying out your experience", lambda: _add("experience", {"items": r["experience"]}) if r["experience"] else None),
        ("Featuring your projects", projects),
        ("Collecting your skills", lambda: _add("skills", {"items": r["skills"]}) if r["skills"] else None),
        ("Adding education", lambda: _add("education", {"items": r["education"]}) if r["education"] else None),
        (
            "Adding contact details",
            lambda: _add("contact", {"email": r["email"], "links": r["links"]}) if (r["email"] or r["links"]) else None,
        ),
        (
            "Adding your photo",
            lambda: _add("image", {"url": photo_url, "align": "right", "pinned": True}) if photo_url else None,
        ),
    ]
    for text, make in steps:
        op = make()
        if not op:
            continue
        narrate(text)
        await emit_op(op)
    narrate("Your page is ready to edit. Demo mode is on, so add a GROQ_API_KEY to enable AI copywriting and chat edits.")


def section_op(kind: str, r: dict, extra: list[dict], photo_url: str | None = None) -> dict | None:
    """One add_block op for a section type, built straight from the parsed resume."""
    if kind == "hero":
        return _add("hero", {k: r[k] for k in ("name", "headline", "location")})
    if kind == "about":
        return _add("about", {"text": r["summary"]}) if r["summary"] else None
    if kind == "experience":
        return _add("experience", {"items": r["experience"]}) if r["experience"] else None
    if kind == "projects":
        items = [*r["projects"], *extra][:6]
        return _add("projects", {"items": items}) if items else None
    if kind == "skills":
        return _add("skills", {"items": r["skills"]}) if r["skills"] else None
    if kind == "education":
        return _add("education", {"items": r["education"]}) if r["education"] else None
    if kind == "contact":
        return _add("contact", {"email": r["email"], "links": r["links"]}) if (r["email"] or r["links"]) else None
    if kind == "image":
        return _add("image", {"url": photo_url, "align": "right", "pinned": True}) if photo_url else None
    return None
