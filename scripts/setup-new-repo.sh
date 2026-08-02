#!/bin/bash
# Run on YOUR Mac as mamoon57 — NOT in Cursor Cloud Agent
# Creates: github.com/mamoon57/ai-devops-orchestrator (clean, no Cursor bot history)

set -euo pipefail

AUTHOR_NAME="Mamoon Idrees"
AUTHOR_EMAIL="mamoon.idrees5@gmail.com"
REPO_NAME="ai-devops-orchestrator"
GITHUB_USER="mamoon57"
SRC="${1:-$HOME/ai-devops-orchestrator-src}"
CV_FILE="$HOME/Projects/mamoon-cv-ats/PROJECTS_TO_BUILD.md"

echo "=== Git identity (Mamoon only — no Cursor) ==="
git config --global user.name "$AUTHOR_NAME"
git config --global user.email "$AUTHOR_EMAIL"

echo "=== Login check ==="
gh auth status | grep -q "account $GITHUB_USER" || {
  echo "Run: gh auth login  (choose GitHub.com → HTTPS → browser → mamoon57)"
  exit 1
}

echo "=== Prepare source ==="
rm -rf "$SRC"
# Clone current main if old repo still exists; else use local folder
if gh repo view "$GITHUB_USER/ai-devops-platform" &>/dev/null; then
  git clone --branch main --single-branch \
    "https://github.com/$GITHUB_USER/ai-devops-platform.git" "$SRC"
else
  echo "Copy your project into: $SRC"
  exit 1
fi

cd "$SRC"
# Remove any interview / stephanie files if present
rm -f docs/stephanie-ai-interview-prep.md 2>/dev/null || true

echo "=== Create new GitHub repo ==="
gh repo create "$REPO_NAME" \
  --public \
  --description "AI code review + CI/CD orchestrator — FastAPI, React, Redis, Docker, K8s by Mamoon Idrees" \
  --clone=false 2>/dev/null || echo "Repo may already exist — continuing"

git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$GITHUB_USER/$REPO_NAME.git"
git push -u origin main --force

echo "=== Update mamoon-cv-ats PROJECTS_TO_BUILD.md ==="
if [ -d "$(dirname "$CV_FILE")" ]; then
  if [ -f "$SRC/PROJECTS_TO_BUILD.md" ]; then
    cp "$SRC/PROJECTS_TO_BUILD.md" "$CV_FILE"
    echo "Updated: $CV_FILE"
  fi
else
  echo "Create folder: $(dirname "$CV_FILE")"
  echo "Then copy: $SRC/PROJECTS_TO_BUILD.md → $CV_FILE"
fi

echo ""
echo "=== DONE ==="
echo "New repo: https://github.com/$GITHUB_USER/$REPO_NAME"
echo "All commits show: $AUTHOR_NAME <$AUTHOR_EMAIL>"
echo ""
echo "Optional: delete old repo (removes PR #1 history forever):"
echo "  gh repo delete $GITHUB_USER/ai-devops-platform --yes"
