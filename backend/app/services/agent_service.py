import asyncio
import json
import re
from typing import Any, AsyncIterator

from ..agent.prompts import BUILD_SYSTEM, EDIT_SYSTEM, build_user_prompt, edit_user_prompt
from ..agent.tools import TOOLS, tool_call_to_op
from ..config import config, has_llm
from ..models.resume import ParsedResume
from .fallback_builder import run_fallback_build, section_op
from .github_service import fetch_github_profile
from .linkedin_service import fetch_linkedin_profile
from .llm import llm
from .page_ops import apply_op, empty_page

Event = dict[str, Any]
# Some models call one tool per turn, and a full page is about 9 calls, so leave headroom.
MAX_TURNS = 16


ORDER = ["hero", "about", "experience", "projects", "skills", "education", "contact"]
ORDER_INDEX = {t: i for i, t in enumerate(ORDER)}


def _missing_sections(resume: dict, extra: list[dict], page: dict) -> list[str]:
    """Section types the resume has content for but the page does not have yet."""
    has = {b["type"] for b in page["blocks"]}
    wanted = {
        "hero": bool(resume["name"] or resume["headline"]),
        "about": bool(resume["summary"]),
        "experience": bool(resume["experience"]),
        "projects": bool(resume["projects"] or extra),
        "skills": bool(resume["skills"]),
        "education": bool(resume["education"]),
        "contact": bool(resume["email"] or resume["links"]),
    }
    return [t for t in ORDER if wanted[t] and t not in has]


def _recover_failed_call(err: Exception) -> tuple[str, dict] | None:
    """Pull {"name":..., "arguments":{...}} out of Groq's failed_generation text, tolerating the odd key order it emits."""
    body = getattr(err, "body", None)
    text = ""
    if isinstance(body, dict):
        text = (body.get("error") or body).get("failed_generation", "") if isinstance(body.get("error") or body, dict) else ""
    try:
        obj = json.loads(text)
    except ValueError:
        return None
    if not isinstance(obj, dict):
        return None
    args = obj.get("arguments")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return None
    if not isinstance(obj.get("name"), str) or not isinstance(args, dict):
        return None
    # the model sometimes puts "type" beside "arguments" instead of inside it
    if obj["name"] == "add_block" and "type" in obj and "type" not in args:
        args = {**args, "type": obj["type"]}
    return obj["name"], args


async def _agent_loop(
    system: str, user_content: str, start: dict, out: list[Event], resume_check: tuple[dict, list[dict]] | None = None
) -> AsyncIterator[Event]:
    """Runs the tool-use loop. Yields events as they happen; the final page is stored in out[0]."""
    page = start
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_content},
    ]
    nudges = 0
    failures = 0
    for _ in range(MAX_TURNS):
        try:
            res = await llm.chat.completions.create(
                model=config.llm_model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.4,
                max_completion_tokens=4096,
            )
        except Exception as err:
            # Groq rejects malformed tool calls with 400 "tool_use_failed". Recover the call if we can, else retry.
            if "tool_use_failed" not in str(err) or failures >= 4:
                raise
            failures += 1
            recovered = _recover_failed_call(err)
            if recovered:
                name, args = recovered
                outcome = tool_call_to_op(name, args, page)
                if outcome.op:
                    page = apply_op(page, outcome.op)
                    yield {"type": "op", "op": outcome.op}
                    await asyncio.sleep(config.build_step_delay_ms / 1000)
            messages.append({"role": "user", "content": "Your last tool call was malformed. Call one tool at a time with valid JSON arguments."})
            continue
        if not res.choices:
            break
        msg = res.choices[0].message
        if msg.content and msg.content.strip():
            yield {"type": "narration", "text": msg.content.strip()}
        calls = [c for c in (msg.tool_calls or []) if c.type == "function"]
        if not calls:
            # Some models stop after the first section. During a build, ask them to carry on.
            missing = _missing_sections(*resume_check, page) if resume_check else []
            if missing and nudges < 3:
                nudges += 1
                messages.append({"role": "assistant", "content": msg.content or "OK."})
                messages.append(
                    {"role": "user", "content": f"The page is not finished. Keep calling add_block now for: {', '.join(missing)}."}
                )
                continue
            break

        messages.append(
            {
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
                    for c in calls
                ],
            }
        )
        for call in calls:
            try:
                inp: Any = json.loads(call.function.arguments) if call.function.arguments else {}
                parse_error = ""
            except ValueError:
                inp, parse_error = {}, "Error: tool arguments were not valid JSON. Send a single valid JSON object."

            if parse_error:
                result = parse_error
            elif call.function.name == "fetch_github":
                username = str(inp.get("username") or "").strip().lstrip("@")
                yield {"type": "narration", "text": f"Fetching GitHub profile & repositories for @{username}…"}
                try:
                    data = await fetch_github_profile(username)
                    result = json.dumps(data)
                except Exception as ferr:
                    result = f"Error fetching GitHub: {ferr}"
            elif call.function.name == "fetch_linkedin":
                li_url = str(inp.get("url") or "").strip()
                yield {"type": "narration", "text": f"Fetching LinkedIn profile ({li_url})…"}
                try:
                    data = await fetch_linkedin_profile(li_url)
                    result = json.dumps(data)
                except Exception as ferr:
                    result = f"Error fetching LinkedIn: {ferr}"
            else:
                outcome = tool_call_to_op(call.function.name, inp, page)
                result = outcome.result
                if outcome.op:
                    page = apply_op(page, outcome.op)
                    yield {"type": "op", "op": outcome.op}
                    await asyncio.sleep(config.build_step_delay_ms / 1000)  # pacing for the "watch it build" effect
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
    out.append(page)  # type: ignore[arg-type]


async def run_build(resume: ParsedResume, extra_projects: list[dict], photo_url: str | None = None) -> AsyncIterator[Event]:
    page = empty_page()
    photo = (photo_url or "").strip() or None
    prompt_photo = None if (photo and photo.startswith("data:")) else photo
    try:
        if has_llm:
            out: list = []
            r = resume.model_dump()
            async for ev in _agent_loop(BUILD_SYSTEM, build_user_prompt(r, extra_projects, prompt_photo), page, out, (r, extra_projects)):
                yield ev
            page = out[0] if out else page
            # Safety net: anything the model skipped is added from the resume so the page is never half-built.
            for kind in _missing_sections(r, extra_projects, page):
                op = section_op(kind, r, extra_projects)
                if op is None:
                    continue
                at = sum(1 for b in page["blocks"] if ORDER_INDEX.get(b["type"], len(ORDER)) < ORDER_INDEX[kind])
                op["index"] = at
                page = apply_op(page, op)
                yield {"type": "op", "op": op}
                await asyncio.sleep(config.build_step_delay_ms / 1000)
            if photo and not any(b["type"] == "image" for b in page["blocks"]):
                op = section_op("image", r, extra_projects, photo)
                if op is not None:
                    page = apply_op(page, op)
                    yield {"type": "op", "op": op}
                    await asyncio.sleep(config.build_step_delay_ms / 1000)
        else:
            queue: list[Event] = []

            async def emit_op(op: dict) -> None:
                nonlocal page
                page = apply_op(page, op)
                queue.append({"type": "op", "op": op})
                await asyncio.sleep(config.build_step_delay_ms / 1000)

            # The scripted builder pushes into `queue`; drain it between steps so events stream in order.
            task = asyncio.create_task(
                run_fallback_build(resume, extra_projects, lambda t: queue.append({"type": "narration", "text": t}), emit_op, photo)
            )
            while not task.done() or queue:
                while queue:
                    yield queue.pop(0)
                if not task.done():
                    await asyncio.sleep(0.02)
            await task
        yield {"type": "done", "page": page}
    except Exception as err:
        yield {"type": "error", "message": friendly_error(err)}


async def run_edit(page: dict, instruction: str) -> AsyncIterator[Event]:
    try:
        if not has_llm:
            yield {
                "type": "narration",
                "text": "Chat edits need a GROQ_API_KEY on the server. You can still drag blocks and edit text directly.",
            }
            yield {"type": "done", "page": page}
            return
        out: list = []
        async for ev in _agent_loop(EDIT_SYSTEM, edit_user_prompt(page, instruction), page, out):
            yield ev
        yield {"type": "done", "page": out[0] if out else page}
    except Exception as err:
        yield {"type": "error", "message": friendly_error(err)}


def friendly_error(err: Exception) -> str:
    msg = str(err)
    if re.search(r"401|invalid api key|authentication", msg, re.I):
        return "The AI service rejected the API key. Check GROQ_API_KEY on the server."
    if re.search(r"429|rate limit", msg, re.I):
        return "Groq rate limit reached. Wait a moment and try again."
    if re.search(r"model.*(not found|decommission|does not exist)|decommissioned", msg, re.I):
        return "That model is not available on Groq. Set GROQ_MODEL to a current tool-capable model."
    return f"Something went wrong while building: {msg}"
