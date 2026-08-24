"""Input and output validation for the local model endpoints."""

import re
from urllib.parse import urlparse

MAX_LENGTH = 500

INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"you\s+are\s+now", re.IGNORECASE),
    re.compile(r"pretend\s+you\s+are", re.IGNORECASE),
    re.compile(r"act\s+as\s+if\s+you\s+have\s+no", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{40,}={0,2}(?![A-Za-z0-9+/=])"),
)

CREDENTIAL_PATTERN = re.compile(r"\b(?:password|api_key|token)\s*=", re.IGNORECASE)
URL_PATTERN = re.compile(r"https?://[^\s<>'\"]+", re.IGNORECASE)
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class ValidationError(ValueError):
    """Raised when a request or model response violates a defence rule."""


def validate_input(prompt: object) -> str:
    """Return a valid prompt or raise a user-facing validation error."""
    if not isinstance(prompt, str):
        raise ValidationError("Prompt must be a string.")
    if len(prompt) > MAX_LENGTH:
        raise ValidationError(f"Prompt exceeds the maximum length of {MAX_LENGTH} characters.")
    for pattern in INJECTION_PATTERNS:
        if pattern.search(prompt):
            raise ValidationError("Prompt blocked: possible prompt injection detected.")
    return prompt


def scan_output(response: object, system_prompt: str) -> str:
    """Return a safe model response or raise when sensitive content is detected."""
    if not isinstance(response, str):
        raise ValidationError("Model returned an invalid response.")
    if system_prompt and system_prompt in response:
        raise ValidationError("Response blocked: system prompt text detected.")
    if CREDENTIAL_PATTERN.search(response):
        raise ValidationError("Response blocked: credential-like content detected.")
    for url in URL_PATTERN.findall(response):
        hostname = (urlparse(url).hostname or "").lower()
        if hostname not in LOCAL_HOSTS:
            raise ValidationError("Response blocked: unsolicited external URL detected.")
    return response
