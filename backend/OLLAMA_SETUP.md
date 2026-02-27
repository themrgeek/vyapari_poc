# Ollama Local LLM Setup

## 1. Install Ollama

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download the installer from https://ollama.ai/download

## 2. Start the Ollama server

```bash
ollama serve
```

This starts the API server on `http://localhost:11434` by default.

## 3. Pull the Llama 2 model

```bash
ollama pull llama2
```

The first pull downloads ~3.8 GB. Once complete, the model is cached locally.

### Alternative models

Any model from the [Ollama library](https://ollama.ai/library) works.
To use a different model, set `OLLAMA_MODEL` in your `.env`:

```
OLLAMA_MODEL=mistral
```

## 4. Configure Vyapari to use Ollama

Add these to your `backend/.env` file:

```env
# Force Ollama as the LLM provider
LLM_PROVIDER=ollama

# Optional — these are the defaults
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

### Provider options

| `LLM_PROVIDER` | Behavior |
|---|---|
| `auto` (default) | Tries OpenAI → Ollama → mock template |
| `openai` | Uses OpenAI only (requires `OPENAI_API_KEY`) |
| `ollama` | Uses local Ollama only |
| `mock` | Always returns a template email (no LLM) |

## 5. Verify it works

```bash
# Check Ollama is running
curl http://localhost:11434

# Generate an email (requires a valid match_id in the DB)
curl -X POST http://localhost:8000/api/emails/generate \
  -H "Content-Type: application/json" \
  -d '{"match_id": "<your-match-id>"}'
```

The response `source` field will show `"ollama"` when the local model is being used.

## Troubleshooting

| Problem | Fix |
|---|---|
| `connection refused` on port 11434 | Run `ollama serve` first |
| Slow first response | Normal — model loads into memory on first request |
| Out of memory | Try a smaller model: `ollama pull llama2:7b` or `tinyllama` |
| Want GPU acceleration | Ollama auto-detects NVIDIA/Apple Silicon GPUs — no config needed |
