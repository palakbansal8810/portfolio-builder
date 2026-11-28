import re

from fastapi import APIRouter, UploadFile

from ..errors import HttpError
from ..services.resume_parser import extract_resume_text, structure_resume

router = APIRouter(prefix="/api/resume")
MAX_BYTES = 5 * 1024 * 1024


@router.post("/parse")
async def parse_resume(file: UploadFile | None = None):
    if file is None or not file.filename or not re.search(r"\.(pdf|docx|txt)$", file.filename, re.I):
        raise HttpError(400, "Upload a PDF, DOCX or TXT resume (5 MB max).")
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HttpError(400, "Upload a PDF, DOCX or TXT resume (5 MB max).")
    try:
        text = await extract_resume_text(data, file.filename)
    except Exception:
        raise HttpError(422, "That file could not be read. Try exporting it again as a PDF or DOCX.")
    try:
        resume = await structure_resume(text)
    except Exception as err:
        raise HttpError(422, str(err) or "Could not read that resume.")
    return {"resume": resume.model_dump()}
