# Step 2 — Ingestion worker

This is the service that actually turns raw Kafka events into searchable data: it reads from Kafka, writes structured rows into Postgres, and computes a vector embedding for each event.

## 1. Set up a Python virtual environment
```bash
cd ingestion-worker
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```
The first `pip install` will take a few minutes — `sentence-transformers` pulls in PyTorch, which is a sizeable download. This is a one-time cost.

## 2. Set your environment variables
From the project root (not the `ingestion-worker` folder), make sure `.env` exists (you already made this in Step 1). The worker reads `DATABASE_URL`, `KAFKA_BROKER`, `KAFKA_TOPIC`, and `EMBEDDING_MODEL` from it.

On Windows, load them into your current terminal session before running Python:
```powershell
Get-Content ../.env | ForEach-Object {
  if ($_ -match '^\s*([^#][^=]*)=(.*)$') {
    [System.Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim())
  }
}
```

## 3. Start the worker
```bash
python consumer.py
```
The first run will download the `all-MiniLM-L6-v2` embedding model (a few hundred MB, one-time). You should then see:
```
Listening on topic 'tyrehero-events' as group 'devpulse-ingestion'...
```
Leave this running in its own terminal.

## 4. In a second terminal, send a test event
```bash
cd ..
pip install kafka-python
python producers/test_producer.py
```

## 5. Watch the worker's terminal
You should see a line like:
```
Ingested + embedded event <uuid> (booking/mechanic_matched)
```

## 6. Confirm it landed in Postgres
```bash
docker exec -it devpulse-postgres-1 psql -U devpulse -d devpulse -c "SELECT event_id, service, event_type, message, embedding IS NOT NULL AS has_embedding FROM events;"
```
You should see your one test row, with `has_embedding = t`.

---

If all of that works, the entire ingest half of DevPulse (Flow A) is proven end to end — the next step is the RAG API (`/api/query`) that actually answers questions using this data.