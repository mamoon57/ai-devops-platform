# AI DevOps platform

Side project — connect a repo (or upload code), run a pipeline, get AI feedback on bugs/security/perf, see builds and deploys on one dashboard.

Not trying to replace GitHub + Datadog. More like a small orchestrator that ties together what I already use separately.

## What it does

1. **Ingest** — GitHub webhook or zip upload
2. **Analyze** — static checks + LLM pass over diffs (optional, needs `OPENAI_API_KEY`)
3. **Pipeline** — lint → test → build → docker image
4. **Deploy** — docker compose locally, k8s manifests included for EKS-style deploy
5. **Dashboard** — build status, logs, AI suggestions panel

## Layout

```
backend/     FastAPI — jobs, pipelines, AI calls, webhooks
frontend/    React dashboard (recharts for metrics)
worker/      Redis queue consumer, runs pipeline stages
k8s/         deployment yaml for backend + worker + redis
.github/     CI for this repo itself
docs/        architecture notes
```

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000/docs
- UI: http://localhost:5173

Without OpenAI key the AI engine falls back to rule-based hints (sql injection patterns, missing auth checks, etc) so you can demo without spend.

## Stack

FastAPI, Redis, React, Docker, GitHub Actions. K8s optional.

Built by [Mamoon Idrees](https://github.com/mamoon57) — platform/devops background, adding LLM bits on top.

**Canonical repo:** [github.com/mamoon57/ai-devops-orchestrator](https://github.com/mamoon57/ai-devops-orchestrator) (use this on CV — clean history, Mamoon Idrees only).
