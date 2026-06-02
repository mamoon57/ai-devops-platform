#!/bin/bash
set -e
cd "$(dirname "$0")/../backend"
python3 -m venv ../.venv
source ../.venv/bin/activate
pip install -q -r requirements.txt
python -c "from app.main import app; print('backend ok:', app.title)"
