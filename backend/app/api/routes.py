from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import orm
from app.models.schemas import (
    AnalysisResult,
    DashboardMetrics,
    PipelineRunOut,
    PipelineStatus,
    RepoCreate,
    RepoOut,
    WebhookPayload,
)
from app.services.ai_engine import analyze_files, analyze_source
from app.services.pipeline import enqueue_run
import json
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/repos", response_model=RepoOut)
def create_repo(body: RepoCreate, db: Session = Depends(get_db)):
    repo = orm.Repo(name=body.name, url=body.url, branch=body.branch)
    db.add(repo)
    db.commit()
    db.refresh(repo)
    return repo


@router.get("/repos", response_model=list[RepoOut])
def list_repos(db: Session = Depends(get_db)):
    return db.query(orm.Repo).order_by(orm.Repo.created_at.desc()).all()


@router.post("/repos/{repo_id}/analyze", response_model=AnalysisResult)
def analyze_repo(repo_id: int, db: Session = Depends(get_db)):
    repo = db.get(orm.Repo, repo_id)
    if not repo:
        raise HTTPException(404, "repo not found")

    sample = '''
@app.post("/login")
def login(user: str, password: str):
    query = "SELECT * FROM users WHERE name='" + user + "'"
    db.execute(query)
    return {"ok": True}
'''
    result = analyze_source(sample, f"{repo.name}/auth.py")
    result.repo_id = repo_id

    record = orm.AnalysisRecord(
        repo_id=repo_id,
        summary=result.summary,
        findings_json=json.dumps([f.model_dump() for f in result.findings]),
    )
    db.add(record)
    db.commit()
    return result


@router.post("/analyze/upload", response_model=AnalysisResult)
async def analyze_upload(file: UploadFile = File(...)):
    content = (await file.read()).decode("utf-8", errors="replace")
    return analyze_source(content, file.filename or "upload.py")


@router.post("/repos/{repo_id}/pipeline", response_model=PipelineRunOut)
def trigger_pipeline(repo_id: int, db: Session = Depends(get_db)):
    repo = db.get(orm.Repo, repo_id)
    if not repo:
        raise HTTPException(404, "repo not found")

    run = orm.PipelineRun(repo_id=repo_id, status=PipelineStatus.queued.value)
    db.add(run)
    db.commit()
    db.refresh(run)
    enqueue_run(run.id)
    return run


@router.get("/pipeline/{run_id}", response_model=PipelineRunOut)
def get_run(run_id: int, db: Session = Depends(get_db)):
    run = db.get(orm.PipelineRun, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    return run


@router.get("/pipeline", response_model=list[PipelineRunOut])
def list_runs(db: Session = Depends(get_db)):
    return db.query(orm.PipelineRun).order_by(orm.PipelineRun.started_at.desc()).limit(50).all()


@router.post("/webhooks/github")
def github_webhook(payload: WebhookPayload, db: Session = Depends(get_db)):
    repo_name = payload.repository.get("full_name", "unknown/repo")
    repo = db.query(orm.Repo).filter(orm.Repo.name == repo_name).first()
    if not repo:
        repo = orm.Repo(name=repo_name, url=payload.repository.get("html_url"))
        db.add(repo)
        db.commit()
        db.refresh(repo)

    run = orm.PipelineRun(repo_id=repo.id, status=PipelineStatus.queued.value)
    db.add(run)
    db.commit()
    db.refresh(run)
    enqueue_run(run.id)
    return {"queued_run_id": run.id}


@router.get("/dashboard", response_model=DashboardMetrics)
def dashboard(db: Session = Depends(get_db)):
    repos = db.query(orm.Repo).count()
    since = datetime.utcnow() - timedelta(days=1)
    runs = db.query(orm.PipelineRun).filter(orm.PipelineRun.started_at >= since).all()
    success = [r for r in runs if r.status == PipelineStatus.success.value]
    rate = (len(success) / len(runs) * 100) if runs else 100.0

    analyses = db.query(orm.AnalysisRecord).all()
    open_findings = 0
    for a in analyses:
        try:
            open_findings += len(json.loads(a.findings_json))
        except json.JSONDecodeError:
            pass

    recent = (
        db.query(orm.PipelineRun)
        .order_by(orm.PipelineRun.started_at.desc())
        .limit(10)
        .all()
    )

    return DashboardMetrics(
        total_repos=repos,
        runs_today=len(runs),
        success_rate=round(rate, 1),
        open_findings=open_findings,
        recent_runs=recent,
    )
