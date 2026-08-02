# New repo setup — Mamoon Idrees only (no Cursor)

This project should live on a **fresh GitHub repo** so your CV and profile show only your name — no Cursor bot, no old PR history.

## Target repo

| | |
|---|---|
| **New (use on CV)** | https://github.com/mamoon57/ai-devops-orchestrator |
| **Old (retire)** | https://github.com/mamoon57/ai-devops-platform |

## One command (run on your Mac)

```bash
chmod +x scripts/setup-new-repo.sh
./scripts/setup-new-repo.sh
```

Requires: `gh auth login` as **mamoon57** (not Cursor).

## What gets updated

| Location | Change |
|----------|--------|
| GitHub | New repo `ai-devops-orchestrator` with same code, Mamoon commits |
| `~/Projects/mamoon-cv-ats/PROJECTS_TO_BUILD.md` | Auto-copied from `PROJECTS_TO_BUILD.md` in this repo |
| Profile README | Change link from `ai-devops-platform` → `ai-devops-orchestrator` |

## Profile README snippet

In [mamoon57/mamoon57](https://github.com/mamoon57/mamoon57) replace:

```markdown
- [ai-devops-platform](https://github.com/mamoon57/ai-devops-platform) — ...
```

With:

```markdown
- [ai-devops-orchestrator](https://github.com/mamoon57/ai-devops-orchestrator) — AI code review + CI/CD dashboard (FastAPI, React, Redis worker)
```

## AWS mapping (for Senior / medical imaging interviews)

| This project | AWS equivalent |
|--------------|----------------|
| FastAPI webhooks | API Gateway + Lambda |
| Redis queue | SQS |
| Worker stages | Lambda / Fargate |
| SQLite job state | DynamoDB |
| File upload | S3 pre-signed URLs |
| docker compose / k8s | ECS / EKS |

## Do NOT push from Cursor Cloud Agent

Pushes from Cursor show **"cursor Bot"** in GitHub timeline. Always push from your Mac after `gh auth login` as mamoon57.
