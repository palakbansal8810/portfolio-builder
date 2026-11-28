import uuid
from dataclasses import dataclass
from typing import Any

from ..models.page import BLOCK_TYPES, THEMES
from ..services.block_schema import normalize_block_data, normalize_style

_defs: list[dict[str, Any]] = [
    {
        "name": "set_theme",
        "description": "Pick the visual theme for the portfolio.",
        "parameters": {"type": "object", "properties": {"theme": {"type": "string", "enum": THEMES}}, "required": ["theme"]},
    },
    {
        "name": "set_style",
        "description": (
            "Customize colours, background pattern, or background image beyond the preset themes. "
            "Use for requests like 'solid crimson background', 'remove the gradients', or 'add flowers in background'. "
            "Give only the fields to change. background/text/accent are hex colours (e.g. crimson = #DC143C). "
            "flat=true removes all gradients and animated colour blobs so the page uses solid colours only. "
            "pattern='flowers' adds a subtle floral/lotus pattern to the background ('none' removes it). "
            "backgroundImage takes a direct https:// image URL (.png, .jpg, .webp, .svg), never a webpage URL. "
            "Text and accent colours are chosen automatically for readability if you omit them."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "background": {"type": "string", "description": "Page background, hex like #DC143C"},
                "text": {"type": "string", "description": "Main text colour, hex"},
                "accent": {"type": "string", "description": "Accent colour for highlights and buttons, hex"},
                "flat": {"type": "boolean", "description": "true = solid colours only, no gradients"},
                "pattern": {"type": "string", "enum": ["flowers", "none"], "description": "Optional background pattern"},
                "backgroundImage": {"type": "string", "description": "Direct https:// image URL for page background, or empty string to clear"},
                "font": {"type": "string", "enum": ["serif", "sans", "mono"], "description": "Font family"},
                "layout": {"type": "string", "enum": ["single", "compact", "wide"], "description": "Page width layout"},
            },
        },
    },
    {
        "name": "add_block",
        "description": (
            "Add a section to the page. Data shapes: hero {name, headline, location, ctaLabel, ctaTarget}; about {text}; "
            "experience {items:[{role, company, period, summary}]}; projects {items:[{title, description, url, tags[]}]}; "
            "skills {items:[string]}; education {items:[{school, degree, period}]}; contact {email, links:[{label, url}]}; "
            "image {url, alt, caption, title, text, align:'left'|'center'|'right', pinned:boolean}; "
            "custom {title, text, align:'left'|'center'|'right'}."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": BLOCK_TYPES},
                "data": {"type": "object", "description": "Content for this block, matching its shape."},
                "index": {"type": "integer", "description": "Optional position. Defaults to the end."},
            },
            "required": ["type", "data"],
        },
    },
    {
        "name": "update_block",
        "description": "Change fields on an existing block. Provide only the fields to change (arrays are replaced whole).",
        "parameters": {
            "type": "object",
            "properties": {"id": {"type": "string"}, "patch": {"type": "object"}},
            "required": ["id", "patch"],
        },
    },
    {
        "name": "move_block",
        "description": "Move a block to a new zero-based position.",
        "parameters": {
            "type": "object",
            "properties": {"id": {"type": "string"}, "toIndex": {"type": "integer"}},
            "required": ["id", "toIndex"],
        },
    },
    {
        "name": "remove_block",
        "description": "Remove a block from the page.",
        "parameters": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]},
    },
    {
        "name": "fetch_github",
        "description": "Fetch public profile info (name, bio, location, avatar, links) and top repositories from a GitHub username.",
        "parameters": {
            "type": "object",
            "properties": {"username": {"type": "string", "description": "GitHub username without @"}},
            "required": ["username"],
        },
    },
    {
        "name": "fetch_linkedin",
        "description": "Fetch public profile metadata (name, headline, summary, location, url) from a LinkedIn profile URL or handle.",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "LinkedIn profile URL or handle"}},
            "required": ["url"],
        },
    },
]

# OpenAI-style function tools, which is what Groq expects.
TOOLS = [{"type": "function", "function": d} for d in _defs]


@dataclass
class ToolOutcome:
    op: dict | None
    result: str
    is_error: bool = False


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def tool_call_to_op(name: str, inp: Any, page: dict[str, Any]) -> ToolOutcome:
    """Validates a tool call from the model and converts it to a page op. Errors go back to the model so it can retry."""
    try:
        inp = inp if isinstance(inp, dict) else {}
        blocks = page["blocks"]
        if name == "set_theme":
            if inp.get("theme") not in THEMES:
                raise ValueError(f"theme must be one of {', '.join(THEMES)}")
            return ToolOutcome({"op": "set_theme", "theme": inp["theme"]}, "Theme set.")
        if name == "set_style":
            patch = {k: inp[k] for k in ("background", "text", "accent", "flat", "pattern", "backgroundImage", "font", "layout") if k in inp}
            if not patch:
                raise ValueError("Provide at least one of background, text, accent, flat, pattern, backgroundImage, font, layout")
            from ..services.block_schema import _bg_image, _hex, _pattern

            for key in ("background", "text", "accent"):
                if key in patch and _hex(patch[key]) is None:
                    raise ValueError(f'"{patch[key]}" is not a valid colour. Use hex like #DC143C.')
            current = dict(page.get("style") or {})
            if patch.get("pattern") == "none":
                current.pop("pattern", None)
                patch.pop("pattern")
            elif "pattern" in patch and _pattern(patch["pattern"]) is None:
                raise ValueError('pattern must be "flowers" or "none"')
            if "backgroundImage" in patch:
                img = str(patch["backgroundImage"]).strip()
                if img == "":
                    current.pop("backgroundImage", None)
                    patch.pop("backgroundImage")
                elif "lottiefiles.com" in img.lower() or img.lower().endswith(".json") or img.lower().endswith(".lottie"):
                    raise ValueError("Lottie animations are not supported. Use pattern='flowers' for a floral background or a direct image URL (.png, .jpg, .webp, .svg).")
                elif _bg_image(img) is None:
                    raise ValueError("backgroundImage must be a direct https:// image URL.")
            if "background" in patch:  # new background: let text/accent be re-derived unless given
                if "text" not in patch:
                    current.pop("text", None)
                if "accent" not in patch:
                    current.pop("accent", None)
            if "background" in patch and "flat" not in patch:
                patch["flat"] = True  # a chosen solid background means no gradients on top of it
            merged = normalize_style({**current, **patch})
            return ToolOutcome({"op": "set_style", "style": merged}, "Style updated.")
        if name == "add_block":
            if inp.get("type") not in BLOCK_TYPES:
                raise ValueError(f"type must be one of {', '.join(BLOCK_TYPES)}")
            block = {
                "id": uuid.uuid4().hex[:8],
                "type": inp["type"],
                "data": normalize_block_data(inp["type"], inp.get("data")),
            }
            op: dict[str, Any] = {"op": "add_block", "block": block}
            if _is_int(inp.get("index")):
                op["index"] = inp["index"]
            return ToolOutcome(op, f"Added {block['type']} block with id {block['id']}.")
        if name == "update_block":
            target = next((b for b in blocks if b["id"] == inp.get("id")), None)
            if not target:
                raise ValueError(f"No block with id {inp.get('id')}")
            patch = inp.get("patch") if isinstance(inp.get("patch"), dict) else {}
            merged = normalize_block_data(target["type"], {**target["data"], **patch})
            return ToolOutcome({"op": "update_block", "id": target["id"], "patch": merged}, "Block updated.")
        if name == "move_block":
            if not any(b["id"] == inp.get("id") for b in blocks):
                raise ValueError(f"No block with id {inp.get('id')}")
            if not _is_int(inp.get("toIndex")):
                raise ValueError("toIndex must be an integer")
            return ToolOutcome({"op": "move_block", "id": inp["id"], "toIndex": inp["toIndex"]}, "Block moved.")
        if name == "remove_block":
            if not any(b["id"] == inp.get("id") for b in blocks):
                raise ValueError(f"No block with id {inp.get('id')}")
            return ToolOutcome({"op": "remove_block", "id": inp["id"]}, "Block removed.")
        raise ValueError(f"Unknown tool {name}")
    except Exception as err:  # validation errors are fed back to the model
        return ToolOutcome(None, f"Error: {err}", True)
