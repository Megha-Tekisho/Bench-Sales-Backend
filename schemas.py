from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class UploadResponse(BaseModel):
    id: int
    filename: str
    skills: List[str]


class ResumeOut(BaseModel):
    id: int
    filename: str
    skills: List[str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class JobDescriptionOut(BaseModel):
    id: int
    filename: str
    skills: List[str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MatchResult(BaseModel):
    match_percentage: float
    matched_skills: List[str]
    missing_skills: List[str]
    extra_skills: List[str] = []
    total_jd_skills: int = 0
    total_resume_skills: int = 0
