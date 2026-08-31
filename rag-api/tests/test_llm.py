"""
Unit tests for services/llm.py — specifically build_prompt(), since it's a
pure function (no DB, no network, no LLM call) and directly determines
whether the RAG pipeline is actually grounded in evidence or not.

Run with: pytest tests/test_llm.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.llm import build_prompt


def test_build_prompt_with_no_events_says_so_honestly():
    """
    If retrieval found nothing, the prompt must tell the LLM that clearly —
    this is what stops it from hallucinating an answer when there's no
    real evidence to ground it in.
    """
    prompt = build_prompt("Was a mechanic matched?", [])
    assert "No matching events were found" in prompt
    assert "Was a mechanic matched?" in prompt


def test_build_prompt_includes_all_provided_events():
    """Every retrieved event's service, type, and message must appear in
    the prompt — if one gets dropped, the LLM can't cite it."""
    events = [
        {
            "occurred_at": "2026-08-20T11:13:56Z",
            "service": "booking",
            "event_type": "mechanic_matched",
            "severity": "info",
            "message": "Mechanic matched for booking within 2.3km radius",
        },
        {
            "occurred_at": "2026-08-20T11:14:00Z",
            "service": "billing",
            "event_type": "fare_calculated",
            "severity": "info",
            "message": "Bill generated: ₹200",
        },
    ]
    prompt = build_prompt("What happened with this booking?", events)

    for e in events:
        assert e["service"] in prompt
        assert e["event_type"] in prompt
        assert e["message"] in prompt


def test_build_prompt_instructs_honesty_over_guessing():
    """The prompt should explicitly tell the model not to guess — this is
    the actual anti-hallucination mechanism, worth locking in with a test
    so a future edit can't accidentally remove it."""
    prompt = build_prompt("Anything?", [])
    assert "honestly" in prompt.lower() or "say so" in prompt.lower()