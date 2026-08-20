# DevPulse — local dev setup (Step 1)

This brings up the four foundation pieces: Kafka, Postgres (with pgvector), Redis, and Ollama. Nothing else depends on code yet — this step is just "does the stack run."

## Prerequisites
- Docker + Docker Compose installed
- ~5GB free disk space (Kafka + Postgres + an Ollama model)

## 1. Copy the env file
```bash
cp .env.example .env
```

## 2. Start everything
```bash
docker compose up -d
```

This starts, in order of what depends on what:
- `zookeeper` → required by Kafka for broker coordination
- `kafka` → the event bus, listening on `localhost:9092`
- `postgres` → with the `pgvector` extension enabled and schema auto-created from `postgres/init.sql`
- `redis` → available on `localhost:6379`
- `ollama` → the local LLM runtime, on `localhost:11434`

## 3. Verify Postgres came up with the right schema
```bash
docker exec -it devpulse-postgres-1 psql -U devpulse -d devpulse -c "\dt"
```
You should see `projects`, `events`, and `queries`. A seed project (`tyrehero-dev`) is already inserted so you have an API key to test with once the ingest API exists.

## 4. Pull a local LLM into Ollama
```bash
docker exec -it devpulse-ollama-1 ollama pull llama3.1:8b
```
This downloads the model once (a few GB) — after that it runs fully offline, no API cost.

## 5. Sanity-check each service
```bash
# Kafka is listening
docker exec -it devpulse-kafka-1 kafka-topics --bootstrap-server localhost:9092 --list

# Redis responds
docker exec -it devpulse-redis-1 redis-cli ping   # should return PONG

# Ollama has the model
docker exec -it devpulse-ollama-1 ollama list
```

## What's next
Once all five containers are healthy, the next step is the **ingestion worker** — a small Python service that consumes from the `tyrehero-events` Kafka topic, writes structured rows into `events`, and fills in the `embedding` column using `sentence-transformers`. That's what actually turns raw Kafka messages into searchable data.