from fastapi import APIRouter

from ..services.github_service import fetch_github_profile, fetch_github_projects

router = APIRouter(prefix="/api/github")


@router.get("/{username}/projects")
async def github_projects(username: str):
    return {"projects": await fetch_github_projects(username)}


@router.get("/{username}/profile")
async def github_profile(username: str):
    return await fetch_github_profile(username)
