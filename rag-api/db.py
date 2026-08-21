import os
import psycopg2
import psycopg2.extras

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://devpulse:devpulse_local_pw@localhost:5432/devpulse")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def get_project_id_by_api_key(conn, api_key: str):
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM projects WHERE api_key = %s", (api_key,))
        row = cur.fetchone()
        return row[0] if row else None


def log_query(conn, project_id: int, question: str, answer: str, retrieved_event_ids: list):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO queries (project_id, question, answer, retrieved_events) VALUES (%s, %s, %s, %s::uuid[])",
            (project_id, question, answer, retrieved_event_ids),
        )
        conn.commit()


def fetch_events(conn, project_id: int, service: str = None, severity: str = None, limit: int = 50):
    query = "SELECT event_id, service, event_type, severity, message, occurred_at FROM events WHERE project_id = %s"
    params = [project_id]
    if service:
        query += " AND service = %s"
        params.append(service)
    if severity:
        query += " AND severity = %s"
        params.append(severity)
    query += " ORDER BY occurred_at DESC LIMIT %s"
    params.append(limit)

    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(query, params)
        return cur.fetchall()