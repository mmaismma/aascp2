#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

python3 -m venv .audit-venv
source .audit-venv/bin/activate
pip install --upgrade pip >/dev/null
pip install pip-audit >/dev/null

echo "=== Baseline (requirements.txt) ==="
pip-audit -r requirements.txt || true

echo
echo "=== Hardened (requirements_pinned.txt) ==="
pip-audit -r requirements_pinned.txt || true
