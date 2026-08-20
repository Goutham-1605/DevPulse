import os
import json
import psycopg2
from psycopg2.extras import Json

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://devpulse:devpulse_local_pw@localhost:5432/devpulse")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def get_project_id_by_api_key(conn, api_key: str):
    """Look up which project an incoming event belongs to."""
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM projects WHERE api_key = %s", (api_key,))
        row = cur.fetchone()
        return row[0] if row else None


def insert_event(conn, project_id: int, event: dict) -> int:
    """Insert the raw event (no embedding yet). Returns the new row's id."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO events (project_id, event_id, service, event_type, severity, message, metadata, occurred_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (event_id) DO NOTHING
            RETURNING id
            """,
            (
                project_id,
                event["event_id"],
                event["service"],
                event["event_type"],
                event["severity"],
                event["message"],
                Json(event.get("metadata", {})),
                event["occurred_at"],
            ),
        )
        row = cur.fetchone()
        conn.commit()
        return row[0] if row else None


def update_embedding(conn, row_id: int, embedding: list):
    """Fill in the embedding column after it's been computed."""
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE events SET embedding = %s WHERE id = %s",
            (embedding, row_id),
        )
        conn.commit()