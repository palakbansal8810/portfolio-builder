from fastapi import APIRouter, Query

from ..services.linkedin_service import fetch_linkedin_profile

router = APIRouter(prefix="/api/linkedin")


@router.get("/profile")
async def linkedin_profile(url: str = Query(..., min_length=2, max_length=300)):
    return await fetch_linkedin_profile(url)
