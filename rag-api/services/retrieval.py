import os
import psycopg2.extras
from sentence_transformers import SentenceTransformer

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Loaded once at startup — same model the ingestion worker uses, so the
# question and the events end up in the same vector space and can be compared.
_model = SentenceTransformer(MODEL_NAME)


def embed_question(question: str) -> list:
    vector = _model.encode(question, normalize_embeddings=True)
    return vector.tolist()


def retrieve_similar_events(conn, project_id: int, query_vector: list, top_k: int = 5):
    """
    pgvector's <=> operator returns cosine distance (lower = more similar).
    We only search within the caller's own project — this is what keeps
    projects isolated from each other's data.
    """
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(
            """
            SELECT event_id, service, event_type, severity, message, metadata, occurred_at,
                   embedding <=> %s::vector AS distance
            FROM events
            WHERE project_id = %s AND embedding IS NOT NULL
            ORDER BY distance ASC
            LIMIT %s
            """,
            (query_vector, project_id, top_k),
        )
        return cur.fetchall()