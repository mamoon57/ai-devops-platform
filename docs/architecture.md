# AI DevOps platform — architecture

Small orchestrator, not a product. Connects pieces I already run separately.

## Flow

```
GitHub push / manual upload
        │
        ▼
   FastAPI (webhooks + REST)
        │
   ┌────┴────┐
   ▼         ▼
 Redis     SQLite
 queue      state
   │
   ▼
 Worker — lint → test → build → deploy stages
   │
   ▼
 Dashboard (React) — status, logs, AI panel
```

## Modules

**AI code engine** (`backend/app/services/ai_engine.py`)
- Rule-based scan always runs (sql concat, hardcoded secrets, etc)
- Optional OpenAI pass when `OPENAI_API_KEY` set
- Returns structured findings for the UI panel

**CI/CD engine** (`pipeline.py` + worker)
- Jobs queued in Redis
- Stages simulated in worker — swap for real subprocess calls to pytest, docker build, kubectl apply
- GitHub webhook at `POST /api/v1/webhooks/github` enqueues on push

**Observability UI** (`frontend/`)
- Polls `/dashboard` and `/pipeline`
- Recharts for success rate + run outcomes
- AI suggestions sidebar

**Deploy**
- `docker compose` for local
- `k8s/` manifests for backend + worker + redis on any cluster

## What I'd do next

- Wire real git clone in worker instead of sample auth.py
- HMAC verify on GitHub webhook secret
- Postgres instead of sqlite for multi-user
- Prometheus metrics endpoint on backend
