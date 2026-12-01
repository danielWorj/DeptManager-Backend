"""
rag_routes.py
--------------
POST /api/query   → répondre à une question filtrée par département
"""

from flask import Blueprint, request, jsonify
from services.rag_service import repondre

rag_bp = Blueprint("rag", __name__)


@rag_bp.post("/api/query")
def query():
    """
    Attend un JSON :
    {
        "question":       "Quels sont les prérequis du module X ?",
        "departement_id": 2
    }

    Retourne :
    {
        "answer":  "...",
        "sources": [{"nom": "...", "page": 3, "score": 0.87}, ...]
    }
    """
    body = request.get_json(force=True, silent=True) or {}

    question = (body.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Le champ 'question' est obligatoire."}), 400

    dept_id = body.get("departement_id")
    if dept_id is None:
        return jsonify({"error": "Le champ 'departement_id' est obligatoire."}), 400
    try:
        dept_id = int(dept_id)
    except (ValueError, TypeError):
        return jsonify({"error": "'departement_id' doit être un entier."}), 400

    try:
        result = repondre(question, dept_id)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Erreur RAG : {str(e)}"}), 500
