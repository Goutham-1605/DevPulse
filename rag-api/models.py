from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class QueryRequest(BaseModel):
    question: str


class Source(BaseModel):
    event_id: str
    service: str
    event_type: str
    message: str
    occurred_at: datetime


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]


class EventOut(BaseModel):
    event_id: str
    service: str
    event_type: str
    severity: str
    message: str
    occurred_at: datetime


class IngestEventRequest(BaseModel):
    service: str
    event_type: str
    severity: str = "info"
    message: str
    metadata: dict = {}


class IngestEventResponse(BaseModel):
    status: str
    event_id: str