"""The page is just JSON: a theme plus an ordered list of blocks.
The agent edits it through ops, the editor renders it, the publisher turns it into HTML."""
from typing import Any, Literal

from pydantic import BaseModel, Field

BlockType = Literal["hero", "about", "experience", "projects", "skills", "education", "contact", "image", "custom"]
ThemeName = Literal["paper", "midnight", "studio"]

BLOCK_TYPES: list[str] = ["hero", "about", "experience", "projects", "skills", "education", "contact", "image", "custom"]
THEMES: list[str] = ["paper", "midnight", "studio"]

# Page ops are plain dicts so they stream to the browser unchanged:
#   {"op": "set_theme", "theme": ...}            {"op": "add_block", "block": {...}, "index"?: int}
#   {"op": "update_block", "id": ..., "patch": {...}}   {"op": "set_field", "id": ..., "path": [...], "value": ...}
#   {"op": "move_block", "id": ..., "toIndex": int}     {"op": "remove_block", "id": ...}
PageOp = dict[str, Any]


class Block(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    type: BlockType
    data: dict[str, Any] = Field(default_factory=dict)


class Page(BaseModel):
    theme: ThemeName = "paper"
    style: dict[str, Any] | None = None   # NEW
    blocks: list[Block] = Field(default_factory=list, max_length=40)