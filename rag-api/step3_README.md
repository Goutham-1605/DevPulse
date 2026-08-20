# Step 3 — RAG API

This is the part that actually answers questions using the events your ingestion worker indexed in Step 2.

## 1. Set up its own virtual environment
The RAG API needs its own venv, separate from `ingestion-worker`'s — different folder, different dependencies.
```bash
cd rag-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Same as before — `sentence-transformers` pulls in PyTorch, so this install takes a few minutes.

## 2. Load your .env variables into this terminal too
(Same PowerShell snippet as Step 2, pointed at the root `.env`.)
```powershell
Get-Content ../.env | ForEach-Object {
  if ($_ -match '^\s*([^#][^=]*)=(.*)$') {
    [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim())
  }
}
```

## 3. Make sure Ollama has a model pulled
If you haven't already:
```bash
docker exec -it devpulse-ollama-1 ollama pull llama3.1:8b
```
(Swap for a smaller model like `llama3.2:3b` if you want a faster pull — just update `OLLAMA_MODEL` in your `.env` to match.)

## 4. Start the API
```bash
uvicorn main:app --reload --port 8000
```
Visit `http://localhost:8000/health` in a browser — should show `{"status":"ok"}`. FastAPI also gives you free interactive docs at `http://localhost:8000/docs`.

## 5. Ask it a real question
With `consumer.py` still running (from Step 2) and at least one test event ingested, send a question using the seed project's API key:

```bash
curl -X POST http://localhost:8000/api/query ^
  -H "Content-Type: application/json" ^
  -H "X-API-Key: dev_local_test_key_change_me" ^
  -d "{\"question\": \"Was a mechanic matched for any bookings?\"}"
```

(Windows `curl` needs `^` for line continuation, or just paste it as one line.)

You should get back JSON with an `answer` field (the LLM's grounded response) and a `sources` array (the actual event(s) it based that answer on).

## 6. Try the live docs instead, if curl is annoying
Go to `http://localhost:8000/docs`, expand `POST /api/query`, click "Try it out," fill in the `X-API-Key` header and a question, and hit Execute — same result, friendlier interface.

---

If this works, **Flow B (asking a question and getting a grounded answer) is proven end to end** — the whole backend of DevPulse is functionally complete. Step 4 after this is the Next.js dashboard, which is just a UI wrapping these same two endpoints (`/api/query` and `/api/events`).