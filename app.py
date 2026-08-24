import os

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a helpful assistant. Answer clearly and honestly.",
)


@app.post("/ask")
def ask():
    payload = request.get_json(silent=True) or {}
    prompt = payload.get("prompt", "")

    response = requests.post(
        f"{OLLAMA_URL.rstrip('/')}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=220,
    )
    response.raise_for_status()
    result = response.json()
    return jsonify(response=result.get("response", ""))

@app.route("/")
def hello_world():
    return render_template("index.html", model=OLLAMA_MODEL)


@app.post("/api/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    messages = payload.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify(error="Send at least one chat message."), 400

    clean_messages = [
        {"role": message.get("role"), "content": message.get("content", "")}
        for message in messages
        if isinstance(message, dict)
        and message.get("role") in {"user", "assistant"}
        and isinstance(message.get("content", ""), str)
        and message.get("content", "").strip()
    ]
    if not clean_messages or clean_messages[-1]["role"] != "user":
        return jsonify(error="The latest message must come from the user."), 400

    try:
        response = requests.post(
            f"{OLLAMA_URL.rstrip('/')}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}]
                + clean_messages,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        result = response.json()
    except requests.RequestException:
        return jsonify(error="Ollama is unavailable. Start Ollama and make sure the model is downloaded."), 503
    except ValueError:
        return jsonify(error="Ollama returned an invalid response."), 502

    reply = result.get("message", {}).get("content", "").strip()
    if not reply:
        return jsonify(error="Ollama returned an empty response."), 502
    return jsonify(message={"role": "assistant", "content": reply})


if __name__ == "__main__":
    print("Starting undefended baseline: /ask has no validation or output scanning.")
    app.run(host="0.0.0.0", port=5001, debug=True)
