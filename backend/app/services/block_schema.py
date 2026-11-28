import re
from typing import Any, Literal

from pydantic import BaseModel

from ..models.page import BLOCK_TYPES, THEMES, Page  # noqa: F401 (re-exported)
from ..models.resume import Experience, Education, Link, Project, Str
from pydantic import Field


class Hero(BaseModel):
    name: Str = ""
    headline: Str = ""
    location: Str = ""
    ctaLabel: Str = ""
    ctaTarget: Str = ""


class About(BaseModel):
    text: Str = ""


class ExperienceBlock(BaseModel):
    items: list[Experience] = Field(default_factory=list)


class ProjectsBlock(BaseModel):
    items: list[Project] = Field(default_factory=list)


class SkillsBlock(BaseModel):
    items: list[str] = Field(default_factory=list)


class EducationBlock(BaseModel):
    items: list[Education] = Field(default_factory=list)


class ContactBlock(BaseModel):
    email: Str = ""
    links: list[Link] = Field(default_factory=list)


class ImageBlock(BaseModel):
    url: Str = ""
    alt: Str = ""
    caption: Str = ""
    title: Str = ""
    text: Str = ""
    align: Literal["left", "center", "right"] = "right"
    pinned: bool = False


class CustomBlock(BaseModel):
    title: Str = ""
    text: Str = ""
    align: Literal["left", "center", "right"] = "left"


SCHEMAS: dict[str, type[BaseModel]] = {
    "hero": Hero,
    "about": About,
    "experience": ExperienceBlock,
    "projects": ProjectsBlock,
    "skills": SkillsBlock,
    "education": EducationBlock,
    "contact": ContactBlock,
    "image": ImageBlock,
    "custom": CustomBlock,
}


def normalize_block_data(block_type: str, data: Any) -> dict[str, Any]:
    """Coerces untrusted block data (from the LLM or the client) into a safe, complete shape."""
    return SCHEMAS[block_type].model_validate(data or {}).model_dump()


def sanitize_page(raw: Any) -> dict[str, Any]:
    page = Page.model_validate(raw)
    return {
        "theme": page.theme,
        "style": normalize_style(page.style),   # NEW
        "blocks": [
            {"id": b.id, "type": b.type, "data": normalize_block_data(b.type, b.data)} for b in page.blocks
        ],
    }


# ---- custom page style (colours / flat background / pattern / image) ----
_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_SAFE_IMG_URL = re.compile(r"^https://[^\s\"'<>()]+$", re.I)
_PATTERNS = {"flowers": "flowers", "floral": "flowers", "flower": "flowers", "lotus": "flowers", "botanical": "flowers"}
_NAMED = {
    "crimson": "#DC143C", "red": "#D62828", "black": "#0A0A0A", "white": "#FFFFFF", "navy": "#0B1B3F",
    "blue": "#1D4ED8", "green": "#15803D", "emerald": "#059669", "teal": "#0F766E", "purple": "#7E22CE",
    "pink": "#DB2777", "orange": "#EA580C", "yellow": "#FACC15", "gold": "#D4A017", "gray": "#4B5563",
    "grey": "#4B5563", "maroon": "#800000", "beige": "#F5F0E6", "cream": "#FFF8E7",
}


def _hex(v: Any) -> str | None:
    if not isinstance(v, str):
        return None
    v = v.strip()
    v = _NAMED.get(v.lower(), v)
    if not _HEX.match(v):
        return None
    if len(v) == 4:
        v = "#" + "".join(c * 2 for c in v[1:])
    return v.upper()


def _lum(h: str) -> float:
    def ch(i: int) -> float:
        c = int(h[i : i + 2], 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(1) + 0.7152 * ch(3) + 0.0722 * ch(5)


def _readable_on(bg: str) -> str:
    return "#FFFFFF" if _lum(bg) < 0.4 else "#111111"


_FONTS = {"serif": "serif", "sans": "sans", "mono": "mono"}
_LAYOUTS = {"single": "single", "compact": "compact", "wide": "wide"}


def _pattern(v: Any) -> str | None:
    if not isinstance(v, str):
        return None
    return _PATTERNS.get(v.strip().lower())


def _bg_image(v: Any) -> str | None:
    if not isinstance(v, str):
        return None
    v = v.strip()
    return v if _SAFE_IMG_URL.match(v) else None


def normalize_style(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    bg, text, accent = _hex(raw.get("background")), _hex(raw.get("text")), _hex(raw.get("accent"))
    flat = bool(raw.get("flat"))
    pattern = _pattern(raw.get("pattern"))
    bg_img = _bg_image(raw.get("backgroundImage"))
    font = _FONTS.get(str(raw.get("font") or "").strip().lower())
    layout = _LAYOUTS.get(str(raw.get("layout") or "").strip().lower())
    if not (bg or text or accent or flat or pattern or bg_img or font or layout):
        return None
    if bg and not text:
        text = _readable_on(bg)
    if bg and not accent:
        accent = text  # a crimson page with a crimson accent would be invisible
    out: dict[str, Any] = {"flat": flat}
    if bg:
        out["background"] = bg
    if text:
        out["text"] = text
    if accent:
        out["accent"] = accent
        out["accentInk"] = _readable_on(accent)
    if pattern:
        out["pattern"] = pattern
    if bg_img:
        out["backgroundImage"] = bg_img
    if font:
        out["font"] = font
    if layout:
        out["layout"] = layout
    return out
