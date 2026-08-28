import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Header, HTTPException

import db
from models import IngestEventRequest, IngestEventResponse
from services.kafka_producer import publish_event

router = APIRouter()


@router.post("/ingest", response_model=IngestEventResponse)
def ingest_event(request: IngestEventRequest, x_api_key: str = Header(...)):
    conn = db.get_connection()
    project_id = db.get_project_id_by_api_key(conn, x_api_key)
    if project_id is None:
        raise HTTPException(status_code=401, detail="Invalid API key")

    event_id = str(uuid.uuid4())
    event = {
        "event_id": event_id,
        "api_key": x_api_key,  # the ingestion worker looks up project_id from this, same as before
        "service": request.service,
        "event_type": request.event_type,
        "severity": request.severity,
        "message": request.message,
        "metadata": request.metadata,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
    }

    publish_event(event)

    return IngestEventResponse(status="accepted", event_id=event_id)