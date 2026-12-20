from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict

WorkMode = Literal["hybrid", "remote", "onsite"]
ApplicationStatus = Literal[
    "saved", "applied", "hr_call", "technical", "offer", "rejected"
]

class ApplicationCreate(BaseModel):
    company: str
    role: str
    work_mode: WorkMode = "hybrid"
    status: ApplicationStatus = "applied"
    job_url: str | None = None
    applied_date: date | None = None
    follow_up_date: date | None = None
    notes: str | None = None

class ApplicationUpdate(BaseModel):
    company: str | None = None
    role: str | None = None
    work_mode: WorkMode | None = None
    status: ApplicationStatus | None = None
    job_url: str | None = None
    applied_date: date | None = None
    follow_up_date: date | None = None
    notes: str | None = None

class ApplicationResponse(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: date
    updated_at: date