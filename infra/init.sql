CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id TEXT PRIMARY KEY,
    started_at TIMESTAMPTZ DEFAULT now(),
    row_count INTEGER NOT NULL,
    status TEXT NOT NULL
);

