from fastapi import APIRouter, Header, HTTPException

import db
from models import QueryRequest, QueryResponse, Source
from services.retrieval import embed_question, retrieve_similar_events
from services.llm import ask_llm

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def query(request: QueryRequest, x_api_key: str = Header(...)):
    conn = db.get_connection()
    project_id = db.get_project_id_by_api_key(conn, x_api_key)
    if project_id is None:
        raise HTTPException(status_code=401, detail="Invalid API key")

    query_vector = embed_question(request.question)
    events = retrieve_similar_events(conn, project_id, query_vector, top_k=5)

    answer = ask_llm(request.question, events)

    db.log_query(conn, project_id, request.question, answer, [str(e["event_id"]) for e in events])

    return QueryResponse(
        answer=answer,
        sources=[
            Source(
                event_id=str(e["event_id"]),
                service=e["service"],
                event_type=e["event_type"],
                message=e["message"],
                occurred_at=e["occurred_at"],
            )
            for e in events
        ],
    )