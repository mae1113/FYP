import os
from flask import Blueprint, request, jsonify
import uuid
from datetime import datetime
from store import get_session

# Shared in-memory store (later replace functions with PostgreSQL queries)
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

stage3_4_bp = Blueprint("stage3_4", __name__, url_prefix="/api")

WEIGHTS = {"feasibility": 0.35, "novelty": 0.30, "impact": 0.35}

def calculate_weighted_score(scores: dict) -> int:
    total = sum((scores.get(k, 0) / 5.0) * w for k, w in WEIGHTS.items())
    return round(total * 100)

# ---------------------------------------------------------
# Stage 03 · Transformation endpoints
# ---------------------------------------------------------

@stage3_4_bp.route("/sessions/<session_id>/stage2", methods=["GET"])
def get_stage2_elements(session_id):
    """Fetch Element Bank from Stage 02 (Extension) to display in transformation.vue."""
    session = get_session(session_id)
    return jsonify({"sessionId": session_id, "elements": session["stage2_elements"]}), 200


@stage3_4_bp.route("/ai/transformation-hint", methods=["POST"])
def generate_transformation_hint():
    """Generate an AI Coach hint based on chosen elements and the Extenics rule."""
    data = request.get_json() or {}
    elements = data.get("elements", [])
    rule = data.get("rule", "Substitution")

    if not elements:
        return jsonify({"error": "Select at least one element first."}), 400

    names = [e.get("title", "") for e in elements if e.get("title")]

    # Fallback heuristic hint when OPENAI_API_KEY is not set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        hint = f"Try applying '{rule}' by combining {', '.join(names)} to reduce space or add a secondary function."
        return jsonify({"hint": hint, "source": "fallback"}), 200

    # Ready for OpenAI integration
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = (
            f"You are an Extenics innovation coach. Give ONE concise, practical 1-sentence design hint "
            f"applying the rule '{rule}' to these elements: {', '.join(names)}."
        )
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=80,
        )
        hint = response.choices[0].message.content.strip()
        return jsonify({"hint": hint, "source": "openai"}), 200
    except Exception as exc:
        return jsonify({"error": f"AI hint failed: {str(exc)}"}), 500


@stage3_4_bp.route("/sessions/<session_id>/stage3/concepts", methods=["GET", "POST"])
def stage3_concepts(session_id):
    """List or save transformed concepts."""
    session = get_session(session_id)

    if request.method == "GET":
        return jsonify({"sessionId": session_id, "concepts": session["stage3_concepts"]}), 200

    data = request.get_json() or {}
    elements = data.get("elements", [])
    rule = data.get("rule")

    if not elements or not rule:
        return jsonify({"error": "Both 'elements' and 'rule' are required."}), 400

    concept = {
        "id": f"c-{uuid.uuid4().hex[:6]}",
        "title": data.get("title") or f"{rule} concept",
        "rule": rule,
        "elements": [e["title"] if isinstance(e, dict) else e for e in elements],
        "summary": data.get("summary") or f"Created using {rule} on {', '.join(e['title'] if isinstance(e, dict) else e for e in elements)}.",
        "scores": {"feasibility": 3, "novelty": 3, "impact": 3},
        "createdAt": datetime.utcnow().isoformat() + "Z",
    }
    session["stage3_concepts"].append(concept)
    return jsonify({"concept": concept, "count": len(session["stage3_concepts"])}), 201


# ---------------------------------------------------------
# Stage 04 · Selection endpoints
# ---------------------------------------------------------

@stage3_4_bp.route("/sessions/<session_id>/stage4/select", methods=["POST"])
def finalize_selection(session_id):
    """Score concepts, rank them server-side, and save the winning selection."""
    session = get_session(session_id)
    data = request.get_json() or {}
    concepts_payload = data.get("concepts", [])
    notes = data.get("notes", "")

    if not concepts_payload:
        return jsonify({"error": "No concepts provided to evaluate."}), 400

    ranked = []
    for item in concepts_payload:
        scores = item.get("scores", {})
        total = calculate_weighted_score(scores)
        ranked.append({**item, "totalScore": total})

    ranked.sort(key=lambda x: x["totalScore"], reverse=True)
    winner = ranked[0]

    session["stage3_concepts"] = ranked
    session["stage4_selection"] = {
        "winningConceptId": winner["id"],
        "winningConcept": winner,
        "notes": notes,
        "savedAt": datetime.utcnow().isoformat() + "Z",
    }

    return jsonify({"selection": session["stage4_selection"], "ranked": ranked}), 200