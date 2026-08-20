from fastapi import APIRouter, Header, HTTPException, Query
from typing import Optional

import db
from models import EventOut

router = APIRouter()


@router.get("/events", response_model=list[EventOut])
def list_events(
    x_api_key: str = Header(...),
    service: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
):
    conn = db.get_connection()
    project_id = db.get_project_id_by_api_key(conn, x_api_key)
    if project_id is None:
        raise HTTPException(status_code=401, detail="Invalid API key")

    rows = db.fetch_events(conn, project_id, service=service, severity=severity, limit=limit)
    return [
        EventOut(
            event_id=str(r["event_id"]),
            service=r["service"],
            event_type=r["event_type"],
            severity=r["severity"],
            message=r["message"],
            occurred_at=r["occurred_at"],
        )
        for r in rows
    ]