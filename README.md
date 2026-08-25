# Project 9 — End-to-End Secure AI Application (Capstone)

This repository contains a secured Flask AI chat service with JWT authentication, prompt-injection validation, output filtering, dependency hardening, and CI security gates.

## Repository Deliverables
- Application code: `app.py`, `security.py`, `validate.py`
- Baseline dependencies: `requirements.txt` (unpinned)
- Hardened dependencies: `requirements_pinned.txt` (strict pins)
- Security CI workflow: `.github/workflows/security-gates.yml`
- Walkthrough and audit scripts: `scripts/`
- Threat model diagram (draw.io): `docs/threat-model.drawio`
- Security architecture document: `docs/security-architecture.md`
- CVE comparison output: `docs/pip-audit-comparison.md` (generated)

## 1) Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements_pinned.txt
```

## 2) Run the secured app
```bash
export JWT_SECRET="dev-only-secret-change-me-32-bytes-min"
python app.py
```

Service runs on `http://127.0.0.1:5001`.

## 3) Terminal walkthrough (required 200 / 401 / 400 flow)
```bash
./scripts/terminal_walkthrough.sh
```
This script demonstrates:
1. Valid JWT request to `/chat` returns `200` with AI response body.
2. Request without JWT returns `401`.
3. Prompt injection request with valid JWT returns `400`.

## 4) pip-audit baseline vs hardened comparison
```bash
source .venv/bin/activate
pip install pip-audit
python scripts/pip_audit_compare.py
cat docs/pip-audit-comparison.md
```

## 5) Security tests
```bash
source .venv/bin/activate
pytest -q
```

## 6) CI Security Gates
Workflow: `.github/workflows/security-gates.yml`
- Unit/integration security tests
- Bandit SAST scan
- pip-audit dependency scan
- detect-secrets scan
