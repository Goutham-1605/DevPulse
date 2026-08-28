import os
import json
from kafka import KafkaProducer

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "tyrehero-events")

# One producer instance, reused across requests — created once at import time.
_producer = KafkaProducer(
    bootstrap_servers=KAFKA_BROKER,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
)


def publish_event(event: dict):
    _producer.send(KAFKA_TOPIC, event)
    _producer.flush()