from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class PipelineStatus(str, Enum):
    queued = "queued"
    lint = "lint"
    test = "test"
    build = "build"
    deploy = "deploy"
    success = "success"
    failed = "failed"


class Severity(str, Enum):
    info = "info"
    warning = "warning"
    critical = "critical"


class RepoCreate(BaseModel):
    name: str
    url: Optional[str] = None
    branch: str = "main"


class RepoOut(BaseModel):
    id: int
    name: str
    url: Optional[str]
    branch: str
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisFinding(BaseModel):
    title: str
    detail: str
    severity: Severity
    file: Optional[str] = None
    suggestion: Optional[str] = None


class AnalysisResult(BaseModel):
    repo_id: int
    summary: str
    findings: list[AnalysisFinding] = Field(default_factory=list)


class PipelineRunOut(BaseModel):
    id: int
    repo_id: int
    status: PipelineStatus
    logs: str = ""
    started_at: datetime
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WebhookPayload(BaseModel):
    ref: str = "refs/heads/main"
    repository: dict = Field(default_factory=dict)
    commits: list = Field(default_factory=list)


class DashboardMetrics(BaseModel):
    total_repos: int
    runs_today: int
    success_rate: float
    open_findings: int
    recent_runs: list[PipelineRunOut]
