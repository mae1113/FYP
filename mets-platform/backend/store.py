import json
import uuid
from datetime import datetime, timezone

from db import connect

SCORE_KEYS = ("feasibility", "novelty", "impact")

def _now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def _concept(row):
    return {
        "id": row["id"], "title": row["title"], "rule": row["rule"],
        "elements": json.loads(row["elements"]), "summary": row["summary"],
        "scores": {k: row[k] for k in SCORE_KEYS}, "createdAt": row["created_at"],
    }

def create_session() -> dict:
    session_id = f"mets-{uuid.uuid4().hex[:8]}"
    with connect() as conn:
        conn.execute("INSERT INTO sessions (id, created_at) VALUES (?, ?)", (session_id, _now()))
    return get_session(session_id)

def get_session(session_id: str) -> dict | None:
    with connect() as conn:
        s = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
        if not s:
            return None
        elements = conn.execute(
            "SELECT id, type, title, description FROM elements WHERE session_id = ? ORDER BY rowid",
            (session_id,)).fetchall()
        concepts = [_concept(r) for r in conn.execute(
            "SELECT * FROM concepts WHERE session_id = ? ORDER BY rowid", (session_id,))]
        sel = conn.execute("SELECT * FROM selections WHERE session_id = ?", (session_id,)).fetchone()

    selection = None
    if sel:
        selection = {
            "winningConceptId": sel["concept_id"],
            "winningConcept": next(c for c in concepts if c["id"] == sel["concept_id"]),
            "notes": sel["notes"], "savedAt": sel["saved_at"],
        }
    return {
        "sessionId": s["id"], "createdAt": s["created_at"],
        "stage1_model": json.loads(s["stage1_model"]) if s["stage1_model"] else None,
        "stage2_elements": [dict(e) for e in elements],
        "stage3_concepts": concepts,
        "stage4_selection": selection,
    }

def add_concept(session_id, title, rule, elements, summary) -> dict:
    concept_id = f"c-{uuid.uuid4().hex[:8]}"
    with connect() as conn:
        conn.execute(
            "INSERT INTO concepts (id, session_id, title, rule, elements, summary, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (concept_id, session_id, title, rule, json.dumps(elements), summary, _now()))
        return _concept(conn.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,)).fetchone())

def save_selection(session_id, ranked, notes):
    """Save every concept's scores and the winner (ranked[0]) in one transaction."""
    with connect() as conn:
        for c in ranked:
            conn.execute(
                "UPDATE concepts SET feasibility = ?, novelty = ?, impact = ? WHERE id = ? AND session_id = ?",
                (*(c["scores"][k] for k in SCORE_KEYS), c["id"], session_id))
        conn.execute(
            "INSERT OR REPLACE INTO selections VALUES (?, ?, ?, ?)",
            (session_id, ranked[0]["id"], notes, _now()))

def get_completed_stages(session: dict) -> list[int]:
    keys = ("stage1_model", "stage2_elements", "stage3_concepts", "stage4_selection")
    return [n for n, key in enumerate(keys, 1) if session.get(key)]
