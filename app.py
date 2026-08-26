import os

import requests
from flask import Flask, jsonify, render_template, request

from security import AuthenticationError, extract_bearer_token, verify_jwt
from validate import ValidationError, scan_output, validate_input

app = Flask(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a helpful assistant. Answer clearly and honestly.",
)
ENABLE_MODEL_FALLBACK = os.getenv("ENABLE_MODEL_FALLBACK", "true").lower() == "true"


def request_model(messages: list[dict[str, str]]) -> str:
    response = requests.post(
        f"{OLLAMA_URL.rstrip('/')}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            "stream": False,
        },
        timeout=120,
    )
    response.raise_for_status()
    body = response.json()
    content = body.get("message", {}).get("content", "")
    if not isinstance(content, str):
        raise ValueError("invalid model response")
    return content.strip()


def fallback_model(prompt: str) -> str:
    return f"I received your prompt securely: {prompt[:180]}"


def parse_messages(payload: dict) -> list[dict[str, str]]:
    if isinstance(payload.get("prompt"), str):
        prompt = validate_input(payload["prompt"])
        return [{"role": "user", "content": prompt}]

    messages = payload.get("messages")
    if not isinstance(messages, list) or not messages:
        raise ValidationError("Provide either a prompt string or a non-empty messages list.")

    clean_messages: list[dict[str, str]] = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        role = message.get("role")
        content = message.get("content", "")
        if role not in {"user", "assistant"} or not isinstance(content, str) or not content.strip():
            continue
        if role == "user":
            content = validate_input(content)
        clean_messages.append({"role": role, "content": content})

    if not clean_messages or clean_messages[-1]["role"] != "user":
        raise ValidationError("The latest message must come from the user.")
    return clean_messages


def authenticated_chat_response() -> tuple[dict, int]:
    token = extract_bearer_token(request.headers.get("Authorization"))
    verify_jwt(token)

    payload = request.get_json(silent=True) or {}
    messages = parse_messages(payload)

    try:
        reply = request_model(messages)
        provider = "ollama"
    except (requests.RequestException, ValueError):
        if not ENABLE_MODEL_FALLBACK:
            return {"error": "AI backend unavailable."}, 503
        reply = fallback_model(messages[-1]["content"])
        provider = "fallback"

    safe_reply = scan_output(reply, SYSTEM_PROMPT)
    if not safe_reply:
        return {"error": "AI backend returned an empty response."}, 502

    return {"response": safe_reply, "provider": provider}, 200


@app.post("/chat")
def chat():
    try:
        body, status = authenticated_chat_response()
        return jsonify(body), status
    except AuthenticationError:
        return jsonify(error="Unauthorized request."), 401
    except ValidationError as error:
        return jsonify(error=str(error)), 400


@app.post("/api/chat")
def api_chat():
    return chat()


@app.route("/")
def hello_world():
    return render_template("index.html", model=OLLAMA_MODEL)


if __name__ == "__main__":
    print("Starting secured Flask app with JWT auth and injection protection.")
    flask_host = os.getenv("FLASK_HOST", "127.0.0.1")
    flask_debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host=flask_host, port=5001, debug=flask_debug)
