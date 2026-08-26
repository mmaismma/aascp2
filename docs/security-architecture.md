# Security Architecture Document

## 1) Authentication and Authorization Control
- **Threat mitigated:** Unauthenticated access to model endpoints.
- **Implementation:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/app.py` in `chat()` and `authenticated_chat_response()` calls `extract_bearer_token()` and `verify_jwt()`.
- **Security function:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/security.py` `verify_jwt()` validates signature, expiration, and required claims.

## 2) Input Validation and Prompt Injection Defense
- **Threat mitigated:** Prompt injection and malicious instruction overrides.
- **Implementation:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/app.py` `parse_messages()` validates every user-originated input.
- **Security function:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/validate.py` `validate_input()` applies deny patterns and max-length controls.

## 3) Output Filtering and Data Exfiltration Prevention
- **Threat mitigated:** System prompt leakage, credential leakage, and unsolicited outbound URL content.
- **Implementation:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/app.py` `authenticated_chat_response()` scans model output before returning it.
- **Security function:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/validate.py` `scan_output()` blocks risky content and returns only safe output.

## 4) Dependency and Supply Chain Risk Reduction
- **Threat mitigated:** Known vulnerable dependency versions.
- **Implementation:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/requirements_pinned.txt` locks approved versions.
- **Security function:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/scripts/pip_audit_compare.py` and `scripts/cve_compare.sh` provide baseline vs hardened CVE visibility.

## 5) CI Security Gate Enforcement
- **Threat mitigated:** Unsafe changes merging without automated checks.
- **Implementation:** `/home/runner/work/aiappsec-capstone/aiappsec-capstone/.github/workflows/security-gates.yml`.
- **Security controls:**
  - `unit-tests` verifies authentication and validation behavior (`tests/test_chat_security.py`).
  - `bandit-sast` checks Python code for common security flaws.
  - `dependency-audit` runs `pip-audit` on pinned dependencies.
  - `secrets-scan` runs `detect-secrets` across repository contents.
