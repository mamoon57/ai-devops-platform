# Projects to Build — Mamoon Idrees

Portfolio repos for CV, ATS, and interview talking points.  
**Owner:** [Mamoon Idrees](https://github.com/mamoon57) · mamoon.idrees5@gmail.com

> Copy this file to: `/Users/mamoonidrees/Projects/mamoon-cv-ats/PROJECTS_TO_BUILD.md`

---

## Status legend

| Status | Meaning |
|--------|---------|
| `live` | On GitHub, runnable, README complete |
| `wip` | In progress |
| `planned` | Not started |

---

## 1. AI DevOps Orchestrator

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/ai-devops-orchestrator |
| **Role fit** | Senior Software Developer · AWS · AI-driven development · CI/CD · production ops |

### One-liner (CV / LinkedIn)

Side-project platform that ingests code (GitHub webhook or upload), runs a CI/CD pipeline, and surfaces AI-assisted security/performance findings on a single dashboard.

### Stack

- **Backend:** Python 3.11, FastAPI, SQLite, Redis queue
- **Frontend:** React, Vite, Recharts
- **AI:** Rule-based static analysis + optional OpenAI pass (GPT-4o-mini)
- **Ops:** Docker Compose, Kubernetes manifests (EKS-style), GitHub Actions CI
- **Patterns:** Webhook-driven jobs, worker queue, structured findings API

### What it demonstrates

- End-to-end **CI/CD orchestration** (lint → test → build → deploy stages)
- **AI in the dev workflow** with human-in-the-loop review (rules always run; LLM optional)
- **Cloud-native layout** — containerized services, K8s deployments, health checks, secrets via env
- **Production-minded API** — webhooks, job status, dashboard metrics, smoke tests
- Transferable to **AWS serverless** (Lambda/API Gateway/SQS/DynamoDB mapping documented in architecture)

### Run locally

```bash
git clone https://github.com/mamoon57/ai-devops-orchestrator.git
cd ai-devops-orchestrator
cp .env.example .env
docker compose up --build
# API: http://localhost:8000/docs
# UI:  http://localhost:5173
```

### Interview talking points

- "Built an event-driven pipeline: webhook → Redis queue → worker stages → dashboard."
- "AI engine merges deterministic rules (SQL injection, hardcoded secrets) with optional LLM findings — never blind trust."
- "Designed for swap-in to real subprocess calls (pytest, docker build, kubectl apply) in the worker."
- "Same architecture maps to AWS: API Gateway → SQS → Lambda → DynamoDB for job state."

### Next build steps

- [ ] HMAC verification on GitHub webhook secret
- [ ] Postgres instead of SQLite for multi-user
- [ ] Prometheus `/metrics` on backend
- [ ] SAM/CloudFormation template for AWS deploy
- [ ] Real git clone in worker (replace sample file upload)

---

## 2. Azure Platform (IaC)

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/azure-platform |

Modular Azure IaC — App Service, APIM, SQL, security baselines, CI/CD, observability.

---

## 3. AWS CI/CD Pipeline

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/devops-aws-cicd-pipeline |

Flask app + Terraform EC2 + GitHub Actions pipeline.

---

## 4. K8s Observability Stack

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/k8s-observability-stack |

Helm chart — Prometheus, Grafana, Alertmanager.

---

## 5. K8s Optimization Suite

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/k8s-optimization-suite |

HPA/KEDA, spot nodes, rightsizing patterns.

---

## 6. LLM Agentic AI (learning repo)

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/llm-agentic-ai |

Agents, tools, RAG, evals — Python examples.

---

## 7. Kubernetes Labs

| Field | Value |
|-------|-------|
| **Status** | `live` |
| **Repo** | https://github.com/mamoon57/kubernetes-labs |

CKA-style Pod, ReplicaSet, Deployment YAML labs.

---

## Repo naming note

**Use:** `ai-devops-orchestrator` (clean repo, Mamoon Idrees commits only)  
**Retire:** `ai-devops-platform` (old repo — closed PR history; do not link on CV)

---

*Last updated: August 2026 · Mamoon Idrees*
