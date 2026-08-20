

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE projects (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    api_key     VARCHAR(64) UNIQUE NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE events (
    id            BIGSERIAL PRIMARY KEY,
    project_id    BIGINT NOT NULL REFERENCES projects(id),
    event_id      UUID NOT NULL UNIQUE,
    service       VARCHAR(50) NOT NULL,
    event_type    VARCHAR(100) NOT NULL,
    severity      VARCHAR(20) NOT NULL,
    message       TEXT NOT NULL,
    metadata      JSONB DEFAULT '{}',
    embedding     VECTOR(384),
    occurred_at   TIMESTAMPTZ NOT NULL,
    created_at    TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_events_project_time ON events (project_id, occurred_at DESC);
CREATE INDEX idx_events_service ON events (service);
CREATE INDEX idx_events_severity ON events (severity);
CREATE INDEX idx_events_embedding ON events USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

CREATE TABLE queries (
    id                BIGSERIAL PRIMARY KEY,
    project_id        BIGINT NOT NULL REFERENCES projects(id),
    question          TEXT NOT NULL,
    answer            TEXT NOT NULL,
    retrieved_events  UUID[] NOT NULL,
    created_at        TIMESTAMPTZ DEFAULT now()
);


INSERT INTO projects (name, api_key) VALUES ('tyrehero-dev', 'dev_local_test_key_change_me');