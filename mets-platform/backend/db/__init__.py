import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = os.getenv("METS_DB", str(Path(__file__).parent / "mets.db"))
SCHEMA = Path(__file__).parent / "schema.sql"


@contextmanager
def connect():
    """One connection per operation: commits on success, rolls back on error."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    """Create tables and the demo session. Safe to run on every start."""
    with connect() as conn:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        conn.execute("INSERT OR IGNORE INTO sessions (id, created_at) VALUES ('demo', '2026-12-25T00:00:00Z')")
        conn.executemany(
            "INSERT OR IGNORE INTO elements VALUES (?, 'demo', ?, ?, ?)",
            [("el-1", "Matter", "Recycled PETG", "Renewable material"),
             ("el-2", "Affair", "Fold to store", "Space-saving action"),
             ("el-3", "Relation", "Hinged connection", "Fixed rotation point"),
             ("el-4", "Matter", "Magnetic insert", "Snaps into position")],
        )
        conn.execute(
            "INSERT OR IGNORE INTO concepts VALUES ('c-1', 'demo', 'Fold-flat caddy', 'Substitution', "
            """'["Recycled PETG", "Fold to store", "Hinged connection"]', """
            "'A collapsible desk organizer that folds flat when not in use.', 4, 4, 5, '2026-12-25T00:00:00Z')"
        )
