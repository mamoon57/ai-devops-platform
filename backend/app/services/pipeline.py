import json
import time
from datetime import datetime

import redis

from app.core.config import settings
from app.models.schemas import PipelineStatus

STAGES = [
    PipelineStatus.lint,
    PipelineStatus.test,
    PipelineStatus.build,
    PipelineStatus.deploy,
]

QUEUE_KEY = "pipeline:queue"


def get_redis() -> redis.Redis:
    return redis.from_url(settings.redis_url, decode_responses=True)


def enqueue_run(run_id: int) -> None:
    r = get_redis()
    r.lpush(QUEUE_KEY, str(run_id))


def run_pipeline_stages(run_id: int, on_log, on_status) -> PipelineStatus:
    """Execute pipeline stages. Called by worker."""
    logs: list[str] = []

    def log(msg: str):
        line = f"[{datetime.utcnow().isoformat()}] {msg}"
        logs.append(line)
        on_log(run_id, "\n".join(logs))

    log(f"pipeline {run_id} started")
    on_status(run_id, PipelineStatus.queued)

    for stage in STAGES:
        on_status(run_id, stage)
        log(f"running {stage.value}...")
        time.sleep(0.4)
        if stage == PipelineStatus.test and run_id % 7 == 0:
            log("tests failed — flaky integration test")
            on_status(run_id, PipelineStatus.failed)
            return PipelineStatus.failed
        log(f"{stage.value} ok")

    on_status(run_id, PipelineStatus.success)
    log("deploy complete")
    return PipelineStatus.success


def cache_metrics(payload: dict) -> None:
    r = get_redis()
    r.set("dashboard:metrics", json.dumps(payload), ex=300)
