import os
import json
import logging
from kafka import KafkaConsumer

import db
from embedder import embed_event

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("devpulse-ingestion")

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "tyrehero-events")
CONSUMER_GROUP = os.getenv("KAFKA_CONSUMER_GROUP", "devpulse-ingestion")

REQUIRED_FIELDS = ["event_id", "api_key", "service", "event_type", "severity", "message", "occurred_at"]


def validate(event: dict) -> bool:
    missing = [f for f in REQUIRED_FIELDS if f not in event]
    if missing:
        log.warning(f"Dropping event, missing fields {missing}: {event}")
        return False
    return True


def main():
    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_BROKER,
        group_id=CONSUMER_GROUP,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    conn = db.get_connection()

    log.info(f"Listening on topic '{KAFKA_TOPIC}' as group '{CONSUMER_GROUP}'...")

    for message in consumer:
        event = message.value

        if not validate(event):
            continue

        project_id = db.get_project_id_by_api_key(conn, event["api_key"])
        if project_id is None:
            log.warning(f"Unknown api_key, dropping event: {event.get('event_id')}")
            continue

        row_id = db.insert_event(conn, project_id, event)
        if row_id is None:
            # ON CONFLICT DO NOTHING — this event_id was already processed
            continue

        vector = embed_event(event)
        db.update_embedding(conn, row_id, vector)

        log.info(f"Ingested + embedded event {event['event_id']} ({event['service']}/{event['event_type']})")


if __name__ == "__main__":
    main()