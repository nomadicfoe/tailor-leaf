from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    company: str = ""
    title: str = ""
    project: str = ""
    dates: str = ""
    location: str = ""
    bullets: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    source: str = "master resume"


class JobAnalysis(BaseModel):
    company: str = ""
    title: str = ""
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    unsupported_gaps_to_flag: list[str] = Field(default_factory=list)


class Selection(BaseModel):
    evidence_index: int
    selected_bullets: list[int] = Field(default_factory=list)
    reason: str = ""
    score: float = 0


class ResumeDraft(BaseModel):
    summary: str
    skills: dict[str, str]
    experience: list[dict]
    projects: list[dict]
    publications: list[str] = Field(default_factory=list)
    claims_used: list[str] = Field(default_factory=list)


class Review(BaseModel):
    overall_score: int = 0
    ats_score: int = 0
    strengths: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)
    required_changes: list[str] = Field(default_factory=list)
    missing_but_unsupported: list[str] = Field(default_factory=list)


class RunRecord(BaseModel):
    date: str
    company: str
    job_title: str
    version: str
    selected_experience: str
    selected_projects: str
    match_score: int
    ats_score: int
    status: str
    resume_path: str
    notes: str = ""
