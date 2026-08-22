"""
Sends several different fake events to Kafka, spanning different services
and severities, so you have real variety to test whether DevPulse's
retrieval actually finds the *right* evidence for different questions
(not just whatever one event happens to exist).

Usage:
    python producers/seed_events.py
"""
import os
import json
import uuid
import time
from datetime import datetime, timezone
from kafka import KafkaProducer

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "tyrehero-events")
TEST_API_KEY = "dev_local_test_key_change_me"

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)

EVENTS = [
    {
        "service": "auth",
        "event_type": "login_failed",
        "severity": "warning",
        "message": "Invalid credentials on login attempt for user account",
        "metadata": {"user_id": "user-789", "attempt_count": 3},
    },
    {
        "service": "booking",
        "event_type": "mechanic_match_timeout",
        "severity": "error",
        "message": "No mechanics found within radius after 30s timeout",
        "metadata": {"booking_id": "test-456", "radius_km": 5},
    },
    {
        "service": "telemetry",
        "event_type": "gps_broadcast_delay",
        "severity": "warning",
        "message": "GPS broadcast latency exceeded 3s threshold for active mechanic",
        "metadata": {"mechanic_id": "mech-101", "latency_ms": 4200},
    },
    {
        "service": "billing",
        "event_type": "fare_calculation_error",
        "severity": "error",
        "message": "Haversine distance calculation failed due to missing coordinates",
        "metadata": {"booking_id": "test-789"},
    },
    {
        "service": "booking",
        "event_type": "mechanic_matched",
        "severity": "info",
        "message": "Mechanic matched for booking within 1.8km radius",
        "metadata": {"booking_id": "test-999", "distance_km": 1.8},
    },
]

for e in EVENTS:
    event = {
        "event_id": str(uuid.uuid4()),
        "api_key": TEST_API_KEY,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        **e,
    }
    producer.send(KAFKA_TOPIC, event)
    print(f"Sent: {e['service']}/{e['event_type']} - {e['message'][:50]}...")
    time.sleep(0.5)  # small gap so timestamps are distinguishable

producer.flush()
print(f"\nSent {len(EVENTS)} varied events to topic '{KAFKA_TOPIC}'.")
print("Watch the ingestion worker's terminal for each one being embedded, then try questions like:")
print('  "Was there a login failure?"')
print('  "Did the GPS broadcast have any delays?"')
print('  "Was there a billing error?"')