CREATE TABLE IF NOT EXISTS sessions (
    id           TEXT PRIMARY KEY,
    created_at   TEXT NOT NULL,
    stage1_model TEXT                -- JSON, filled by Stage 1
);

CREATE TABLE IF NOT EXISTS elements (  -- written by Stage 2, read by Stage 3
    id          TEXT PRIMARY KEY,
    session_id  TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    type        TEXT NOT NULL CHECK (type IN ('Matter', 'Affair', 'Relation')),
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS concepts (  -- Stage 3 output, scored in Stage 4
    id          TEXT PRIMARY KEY,
    session_id  TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    title       TEXT NOT NULL,
    rule        TEXT NOT NULL,
    elements    TEXT NOT NULL,       -- JSON list of element titles
    summary     TEXT NOT NULL,
    feasibility INTEGER NOT NULL DEFAULT 3 CHECK (feasibility BETWEEN 0 AND 5),
    novelty     INTEGER NOT NULL DEFAULT 3 CHECK (novelty BETWEEN 0 AND 5),
    impact      INTEGER NOT NULL DEFAULT 3 CHECK (impact BETWEEN 0 AND 5),
    created_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS selections (  -- one winner per session
    session_id TEXT PRIMARY KEY REFERENCES sessions(id) ON DELETE CASCADE,
    concept_id TEXT NOT NULL REFERENCES concepts(id) ON DELETE CASCADE,
    notes      TEXT NOT NULL DEFAULT '',
    saved_at   TEXT NOT NULL
);
