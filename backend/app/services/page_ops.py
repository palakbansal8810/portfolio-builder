from typing import Any

from ..models.page import Page, PageOp


def empty_page() -> dict[str, Any]:
    return {"theme": "paper", "style": None, "blocks": []}


def _set_in(obj: Any, path: list, value: Any) -> Any:
    if not path:
        return value
    head, *rest = path
    if isinstance(obj, list):
        copy: Any = list(obj)
        if isinstance(head, int) and 0 <= head < len(copy):
            copy[head] = _set_in(copy[head], rest, value)
        elif isinstance(head, int) and head == len(copy):
            copy.append(_set_in(None, rest, value))
        return copy
    copy = dict(obj or {})
    copy[head] = _set_in(copy.get(head), rest, value)
    return copy


def apply_op(page: dict[str, Any], op: PageOp) -> dict[str, Any]:
    """Pure reducer. The frontend ships an identical (TypeScript) copy so both sides always agree."""
    kind = op["op"]
    blocks = list(page["blocks"])
    if kind == "set_theme":
        return {**page, "theme": op["theme"], "style": None}  # picking a preset clears custom colours
    if kind == "set_style":
        return {**page, "style": op["style"]}
    if kind == "add_block":
        at = op.get("index")
        at = len(blocks) if at is None else min(max(at, 0), len(blocks))
        blocks.insert(at, op["block"])
        return {**page, "blocks": blocks}
    if kind == "update_block":
        return {**page, "blocks": [{**b, "data": {**b["data"], **op["patch"]}} if b["id"] == op["id"] else b for b in blocks]}
    if kind == "set_field":
        return {**page, "blocks": [{**b, "data": _set_in(b["data"], op["path"], op["value"])} if b["id"] == op["id"] else b for b in blocks]}
    if kind == "move_block":
        src = next((i for i, b in enumerate(blocks) if b["id"] == op["id"]), -1)
        if src < 0:
            return page
        moved = blocks.pop(src)
        blocks.insert(min(max(op["toIndex"], 0), len(blocks)), moved)
        return {**page, "blocks": blocks}
    if kind == "remove_block":
        return {**page, "blocks": [b for b in blocks if b["id"] != op["id"]]}
    return page


def page_to_dict(page: Page) -> dict[str, Any]:
    return page.model_dump()
