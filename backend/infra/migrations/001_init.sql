CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS circulars (
    id BIGSERIAL PRIMARY KEY,
    circular_no TEXT NOT NULL,
    title TEXT NOT NULL,
    authority TEXT,
    scheme_code TEXT,
    effective_date DATE,
    content_hash TEXT NOT NULL UNIQUE,
    is_superseded BOOLEAN NOT NULL DEFAULT FALSE,
    superseded_by_id BIGINT REFERENCES circulars(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ingestion_jobs (
    id BIGSERIAL PRIMARY KEY,
    circular_id BIGINT NOT NULL REFERENCES circulars(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'queued', -- queued | processing | completed | failed | dead_letter
    attempts INT NOT NULL DEFAULT 0,
    error_detail TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS circular_chunks (
    id BIGSERIAL PRIMARY KEY,
    circular_id BIGINT NOT NULL REFERENCES circulars(id) ON DELETE CASCADE,
    clause_ref TEXT,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', coalesce(clause_ref, '') || ' ' || content)) STORED,
    embedding VECTOR(1536),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_circular_chunks_tsv ON circular_chunks USING GIN (tsv);
CREATE INDEX IF NOT EXISTS idx_circular_chunks_embedding ON circular_chunks USING HNSW (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);