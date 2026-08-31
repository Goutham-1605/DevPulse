"""
Unit tests for models.py — confirming validation and defaults behave as
the rest of the app assumes they do (e.g. routes/ingest.py relies on
severity defaulting to "info" and metadata defaulting to {}).

Run with: pytest tests/test_models.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from pydantic import ValidationError
from models import IngestEventRequest, QueryRequest


def test_ingest_event_defaults():
    event = IngestEventRequest(service="auth", event_type="login_failed", message="test")
    assert event.severity == "info"
    assert event.metadata == {}


def test_ingest_event_requires_message():
    with pytest.raises(ValidationError):
        IngestEventRequest(service="auth", event_type="login_failed")


def test_ingest_event_accepts_custom_severity_and_metadata():
    event = IngestEventRequest(
        service="billing",
        event_type="fare_calculation_error",
        severity="error",
        message="Haversine calculation failed",
        metadata={"sosId": "abc123"},
    )
    assert event.severity == "error"
    assert event.metadata["sosId"] == "abc123"


def test_query_request_requires_question():
    with pytest.raises(ValidationError):
        QueryRequest()

    q = QueryRequest(question="Was a mechanic matched?")
    assert q.question == "Was a mechanic matched?"