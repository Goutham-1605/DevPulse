"""
Sends one fake event to Kafka so you can verify the whole pipeline —
Kafka -> ingestion worker -> Postgres + embedding — works end to end,
before TyreHero (or any real service) is wired up.

Usage:
    python producers/test_producer.py
"""
import os
import json
import uuid
from datetime import datetime, timezone
from kafka import KafkaProducer

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "tyrehero-events")

# Matches the seed project inserted by postgres/init.sql
TEST_API_KEY = "dev_local_test_key_change_me"

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

event = {
    "event_id": str(uuid.uuid4()),
    "api_key": TEST_API_KEY,
    "service": "booking",
    "event_type": "mechanic_matched",
    "severity": "info",
    "message": "Mechanic matched for booking within 2.3km radius",
    "metadata": {"booking_id": "test-123", "distance_km": 2.3, "matched_mechanic_id": "mech-456"},
    "occurred_at": datetime.now(timezone.utc).isoformat(),
}

producer.send(KAFKA_TOPIC, event)
producer.flush()

print(f"Sent test event {event['event_id']} to topic '{KAFKA_TOPIC}'")
print("Check the ingestion worker's logs, then query Postgres:")
print("  SELECT event_id, service, event_type, message, embedding IS NOT NULL AS has_embedding FROM events;")