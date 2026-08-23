# Local AI Chat Lab

A small Flask chat application that sends conversation messages to a local Ollama model.

## Setup

Install Ollama and download the default model:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3
ollama list
```

Create a virtual environment and install the Python dependencies:

```bash
python3 -m venv ai-lab
source ai-lab/bin/activate
pip install -r requirements.txt
```

Start Ollama and the Flask app in separate terminals:

```bash
ollama serve
python app.py
```

Open http://localhost:5000 and send a message. Check that the model is loaded with:

```bash
ollama ps
```

The app defaults to `llama3` at `http://localhost:11434`. Override these values with `OLLAMA_MODEL` and `OLLAMA_URL` when needed.
