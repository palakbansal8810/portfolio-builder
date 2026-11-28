import asyncio
import io
import json
import re
from urllib.parse import urlparse

from ..config import config, has_gemini, has_llm
from ..models.resume import ParsedResume
from .llm import gemini, llm


def _extract_sync(data: bytes, filename: str) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if name.endswith(".docx"):
        from docx import Document

        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines.append(" | ".join(c.text for c in row.cells))
        return "\n".join(lines)
    return data.decode("utf8", errors="replace")


async def extract_resume_text(data: bytes, filename: str) -> str:
    return await asyncio.to_thread(_extract_sync, data, filename)


RESUME_SYSTEM = """Extract the resume text into JSON. Reply with JSON only, no prose and no code fences.
Schema: {"name":"","headline":"","email":"","location":"","summary":"","experience":[{"role":"","company":"","period":"","summary":""}],"education":[{"school":"","degree":"","period":""}],"skills":[""],"projects":[{"title":"","description":"","url":"","tags":[""]}],"links":[{"label":"","url":""}]}
Rules: copy facts exactly, never invent anything, use "" for unknown fields, keep each experience summary to one or two sentences, and put GitHub/LinkedIn/website URLs in links."""


async def structure_resume(text: str) -> ParsedResume:
    clean = text.replace("\x00", "").strip()
    if len(clean) < 20:
        raise ValueError("No readable text found in that file. Try a text-based PDF or a DOCX.")
    if not (has_gemini or has_llm):
        return heuristic_parse(clean)

    # Prefer Gemini for parsing; fall back to the Groq model if only that key is set.
    client, model = (gemini, config.gemini_model) if has_gemini else (llm, config.llm_model)
    request = dict(
        model=model,
        temperature=0,
        max_tokens=8192,  # max_tokens is the name both Gemini's and Groq's OpenAI-compatible APIs accept
        messages=[
            {"role": "system", "content": RESUME_SYSTEM},
            {"role": "user", "content": clean[:30000]},
        ],
    )
    try:
        try:
            # JSON mode keeps the output parseable; retry without it if the model rejects it.
            res = await client.chat.completions.create(**request, response_format={"type": "json_object"})
        except Exception as first:
            print(f"[resume parser] JSON mode failed on {model}: {first!r}. Retrying without it.")
            res = await client.chat.completions.create(**request)
        raw = (res.choices[0].message.content or "") if res.choices else ""
        raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
        start, end = raw.find("{"), raw.rfind("}")
        if start < 0 or end < start:
            raise ValueError("model returned no JSON")
        return ParsedResume.model_validate(json.loads(raw[start : end + 1]))
    except Exception as err:
        # Never block the user: log the real cause in the server console and use the rule-based parser.
        print(f"[resume parser] AI parsing failed on {model}: {err!r}. Using the basic parser instead.")
        return heuristic_parse(clean)

    # Prefer Gemini for parsing; fall back to the Groq model if only that key is set.
    client, model = (gemini, config.gemini_model) if has_gemini else (llm, config.llm_model)
    request = dict(
        model=model,
        temperature=0,
        max_completion_tokens=4096,
        messages=[
            {"role": "system", "content": RESUME_SYSTEM},
            {"role": "user", "content": clean[:30000]},
        ],
    )
    try:
        # JSON mode keeps the output parseable; fall back to a plain request if the model rejects it.
        res = await client.chat.completions.create(**request, response_format={"type": "json_object"})
    except Exception as first:
        try:
            res = await client.chat.completions.create(**request)
        except Exception as err:
            msg = str(err) or str(first)
            if re.search(r"429|quota|rate", msg, re.I):
                raise ValueError("The AI parser hit its free-tier limit. Wait a minute and try again.")
            if re.search(r"401|403|api key|permission", msg, re.I):
                raise ValueError("The AI parser rejected the API key. Check GEMINI_API_KEY in backend/.env.")
            raise ValueError(f"The AI parser failed: {msg[:160]}")
    raw = (res.choices[0].message.content or "") if res.choices else ""
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end < start:
        raise ValueError("Could not read the resume structure. Please try again.")
    try:
        return ParsedResume.model_validate(json.loads(raw[start : end + 1]))
    except ValueError:
        raise ValueError("Could not read the resume structure. Please try again.")


# --- Demo-mode parser: rough, rule-based. The LLM parser is far better. ---
HEADINGS = {
    "summary": re.compile(r"^(summary|about|profile|objective)$", re.I),
    "experience": re.compile(r"^(experience|work experience|employment|work history)$", re.I),
    "education": re.compile(r"^education$", re.I),
    "skills": re.compile(r"^(skills|technical skills|technologies)$", re.I),
    "projects": re.compile(r"^projects?$", re.I),
}


def _groups(lines: list[str]) -> list[list[str]]:
    blocks = re.split(r"\n{2,}", "\n".join(lines))
    return [[l for l in b.split("\n") if l] for b in blocks if any(b.split("\n"))]


def heuristic_parse(text: str) -> ParsedResume:
    sections: dict[str, list[str]] = {}
    current = "top"
    for raw in re.split(r"\r?\n", text):
        line = raw.strip()
        key = next((k for k, rx in HEADINGS.items() if rx.match(re.sub(r"[:\s]+$", "", line))), None)
        if key:
            current = key
        else:
            sections.setdefault(current, []).append(line)

    top = [l for l in sections.get("top", []) if l]
    has_year = lambda l: re.search(r"\d{4}", l)
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)

    links = []
    for m in list(re.finditer(r"https?://[^\s)]+", text))[:5]:
        host = urlparse(m.group(0)).hostname or m.group(0)
        links.append({"label": host.removeprefix("www."), "url": m.group(0)})

    return ParsedResume.model_validate(
        {
            "name": top[0] if top else "",
            "headline": top[1] if len(top) > 1 and "@" not in top[1] else "",
            "email": email.group(0) if email else "",
            "summary": " ".join(l for l in sections.get("summary", []) if l),
            "experience": [
                {
                    "role": g[0],
                    "company": "",
                    "period": next((l for l in g if has_year(l)), ""),
                    "summary": " ".join(l for l in g[1:] if not has_year(l)),
                }
                for g in _groups(sections.get("experience", []))
            ],
            "education": [
                {"school": g[0], "degree": g[1] if len(g) > 1 else "", "period": next((l for l in g if has_year(l)), "")}
                for g in _groups(sections.get("education", []))
            ],
            "skills": [s.strip() for s in re.split(r"[,•|;]", ",".join(sections.get("skills", []))) if s.strip()][:30],
            "projects": [{"title": g[0], "description": " ".join(g[1:])} for g in _groups(sections.get("projects", []))],
            "links": links,
        }
    )
