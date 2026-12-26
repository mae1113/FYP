import os
from flask import Blueprint, request, jsonify, session
from datetime import datetime
from store import get_session, add_concept, save_selection, SCORE_KEYS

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

    titles = [e["title"] if isinstance(e, dict) else e for e in elements]
    concept = add_concept(
        session_id,
        title=data.get("title") or f"{rule} concept",
        rule=rule,
        elements=titles,
        summary=data.get("summary") or f"Created using {rule} on {', '.join(titles)}.",
    )
    return jsonify({"concept": concept, "count": len(session["stage3_concepts"])}), 201


# ---------------------------------------------------------
# Stage 04 · Selection endpoints
# ---------------------------------------------------------

@stage3_4_bp.route("/sessions/<session_id>/stage4/select", methods=["POST"])
def finalize_selection(session_id):
    """Score concepts, rank them server-side, and save the winning selection."""
    session = get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    data = request.get_json() or {}
    payload = data.get("concepts", [])
    if not payload:
        return jsonify({"error": "No concepts provided to evaluate."}), 400

    # Only saved concepts can be ranked; the client supplies just the scores.
    saved = {c["id"]: c for c in session["stage3_concepts"]}
    ranked = []
    for item in payload:
        concept = saved.get(item.get("id"))
        if not concept:
            return jsonify({"error": f"Unknown concept: {item.get('id')}"}), 400
        scores = {**concept["scores"], **item.get("scores", {})}
        if any(type(scores[k]) is not int or not 0 <= scores[k] <= 5 for k in SCORE_KEYS):
            return jsonify({"error": "Scores must be whole numbers from 0 to 5."}), 400
        ranked.append({**concept, "scores": scores, "totalScore": calculate_weighted_score(scores)})

    ranked.sort(key=lambda c: c["totalScore"], reverse=True)
    save_selection(session_id, ranked, data.get("notes", ""))
    selection = get_session(session_id)["stage4_selection"]
    selection["winningConcept"] = ranked[0]
    return jsonify({"selection": selection, "ranked": ranked}), 200