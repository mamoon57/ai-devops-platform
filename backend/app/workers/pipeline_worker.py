import time
from datetime import datetime

from app.core.database import SessionLocal, init_db
from app.models.orm import PipelineRun
from app.models.schemas import PipelineStatus
from app.services.pipeline import get_redis, run_pipeline_stages, QUEUE_KEY

init_db()


def update_run(run_id: int, status: PipelineStatus, logs: str | None = None, finished: bool = False):
    db = SessionLocal()
    try:
        run = db.get(PipelineRun, run_id)
        if not run:
            return
        run.status = status.value
        if logs is not None:
            run.logs = logs
        if finished:
            run.finished_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()


def main():
    r = get_redis()
    print("pipeline worker listening on", QUEUE_KEY)
    while True:
        item = r.brpop(QUEUE_KEY, timeout=5)
        if not item:
            continue
        _, run_id_str = item
        run_id = int(run_id_str)

        def on_log(rid, text):
            update_run(rid, PipelineStatus.lint, logs=text)

        def on_status(rid, st):
            update_run(rid, st)

        final = run_pipeline_stages(run_id, on_log, on_status)
        db = SessionLocal()
        run = db.get(PipelineRun, run_id)
        if run:
            run.status = final.value
            run.finished_at = datetime.utcnow()
            db.commit()
        db.close()


if __name__ == "__main__":
    main()
