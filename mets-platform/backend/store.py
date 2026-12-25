import uuid
from datetime import datetime

# Shared in-memory store (later replace with PostgreSQL queries)
SESSIONS = {
    "demo": {
        "sessionId": "demo",
        "createdAt": "2026-12-25T00:00:00Z",
        "stage1_model": None,
        "stage2_elements": [
            {"id": "el-1", "type": "Matter", "title": "Recycled PETG", "description": "Renewable material"},
            {"id": "el-2", "type": "Affair", "title": "Fold to store", "description": "Space-saving action"},
            {"id": "el-3", "type": "Relation", "title": "Hinged connection", "description": "Fixed rotation point"},
            {"id": "el-4", "type": "Matter", "title": "Magnetic insert", "description": "Snaps into position"},
        ],
        "stage3_concepts": [
            {
                "id": "c-1",
                "title": "Fold-flat caddy",
                "rule": "Substitution",
                "elements": ["Recycled PETG", "Fold to store", "Hinged connection"],
                "summary": "A collapsible desk organizer that folds flat when not in use.",
                "scores": {"feasibility": 4, "novelty": 4, "impact": 5},
            }
        ],
        "stage4_selection": None,
    }
}


def create_session() -> dict:
    session_id = f"mets-{uuid.uuid4().hex[:8]}"
    SESSIONS[session_id] = {
        "sessionId": session_id,
        "createdAt": datetime.utcnow().isoformat() + "Z",
        "stage1_model": None,
        "stage2_elements": [],
        "stage3_concepts": [],
        "stage4_selection": None,
    }
    return SESSIONS[session_id]


def get_session(session_id: str) -> dict | None:
    return SESSIONS.get(session_id)


def get_completed_stages(session: dict) -> list[int]:
    completed = []
    if session.get("stage1_model"):
        completed.append(1)
    if session.get("stage2_elements"):
        completed.append(2)
    if session.get("stage3_concepts"):
        completed.append(3)
    if session.get("stage4_selection"):
        completed.append(4)
    return completed