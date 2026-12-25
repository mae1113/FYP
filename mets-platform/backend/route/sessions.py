from flask import Blueprint, jsonify
from store import create_session, get_session, get_completed_stages

sessions_bp = Blueprint("sessions", __name__, url_prefix="/api/sessions")

@sessions_bp.route("", methods=["POST"])
def start_session():
    """Create a brand new METS session for a user."""
    session = create_session()
    return jsonify({
        "sessionId": session["sessionId"],
        "completedStages": [],
    }), 201


@sessions_bp.route("/<session_id>", methods=["GET"])
def read_session(session_id):
    """Return full session status + completed stage numbers."""
    session = get_session(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    return jsonify({
        "sessionId": session["sessionId"],
        "completedStages": get_completed_stages(session),
        "stage1_model": session["stage1_model"],
        "stage2_elements": session["stage2_elements"],
        "stage3_concepts": session["stage3_concepts"],
        "stage4_selection": session["stage4_selection"],
    }), 200