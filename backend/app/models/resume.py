from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field


def _none_to_empty(v):
    return "" if v is None else v


Str = Annotated[str, BeforeValidator(_none_to_empty)]


class Experience(BaseModel):
    role: Str = ""
    company: Str = ""
    period: Str = ""
    summary: Str = ""


class Education(BaseModel):
    school: Str = ""
    degree: Str = ""
    period: Str = ""


class Project(BaseModel):
    title: Str = ""
    description: Str = ""
    url: Str = ""
    tags: list[str] = Field(default_factory=list)


class Link(BaseModel):
    label: Str = ""
    url: Str = ""


class ParsedResume(BaseModel):
    name: Str = ""
    headline: Str = ""
    email: Str = ""
    location: Str = ""
    summary: Str = ""
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    links: list[Link] = Field(default_factory=list)
