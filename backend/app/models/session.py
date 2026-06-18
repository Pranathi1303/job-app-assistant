"""
Pydantic models representing the shape of data stored in MongoDB.
Each "session" = one resume-vs-job-description analysis run.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class SessionCreate(BaseModel):
    """What the client sends to start a new analysis."""
    job_description: str
    resume_text: str


class AgentOutput(BaseModel):
    """Structured result produced by the agent crew."""
    job_requirements: Optional[str] = None      # Agent 1 output
    gap_analysis: Optional[str] = None           # Agent 2 output
    tailored_summary: Optional[str] = None       # Agent 3 output
    fit_score: Optional[int] = None               # Agent 4 output (0-100)
    improvement_suggestions: Optional[str] = None # Agent 4 output


class Session(BaseModel):
    """Full session record as stored in MongoDB."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_description: str
    resume_text: str
    status: str = "pending"   # pending -> running -> completed -> failed
    result: Optional[AgentOutput] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}
