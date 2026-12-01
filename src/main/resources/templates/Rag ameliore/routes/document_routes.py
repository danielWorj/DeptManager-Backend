"""
document_routes.py
-------------------
GET    /api/departements                    → liste tous les départements
GET    /api/departements/<id>/documents     → documents d'un département
GET    /api/documents                       → tous les documents
GET    /api/documents/<id>                  → un document
POST   /api/documents                       → créer + vectoriser (multipart/form-data)
DELETE /api/documents/<id>                  → supprimer document + vecteurs
GET    /api/departements/<id>/stats         → stats ChromaDB du département
"""

import threading
from flask import Blueprint, request, jsonify

from services.document_service import (
    create_document,
    get_all_documents,
    get_all_departements,
    get_document_by_id,
    get_documents_by_departement,
    delete_document,
    update_statut_vector,
)
from services.vector_service import (
    vectoriser_document,
    supprimer_vecteurs_document,
    stats_collection,
)

document_bp = Blueprint("documents", __name__)


# ── Départements ──────────────────────────────────────────────────────────────

@document_bp.get("/api/departements")
def list_departements():
    try:
        depts = get_all_departements()
        return jsonify(depts), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.get("/api/departements/<int:dept_id>/documents")
def list_documents_par_dept(dept_id: int):
    try:
        docs = get_documents_by_departement(dept_id)
        return jsonify(docs), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.get("/api/departements/<int:dept_id>/stats")
def stats_dept(dept_id: int):
    try:
        stats = stats_collection(dept_id)
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Documents ─────────────────────────────────────────────────────────────────

@document_bp.get("/api/documents")
def list_all_documents():
    try:
        docs = get_all_documents()
        return jsonify(docs), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.get("/api/documents/<int:doc_id>")
def get_document(doc_id: int):
    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document introuvable"}), 404
    return jsonify(doc), 200


@document_bp.post("/api/documents")
def upload_document():
    """
    Attend un multipart/form-data avec :
      - nom            (str)
      - departement_id (int)
      - file           (PDF)
    """
    # Validation des champs
    nom = (request.form.get("nom") or "").strip()
    if not nom:
        return jsonify({"error": "Le champ 'nom' est obligatoire."}), 400

    dept_id_raw = request.form.get("departement_id")
    if not dept_id_raw or not dept_id_raw.isdigit():
        return jsonify({"error": "Le champ 'departement_id' est obligatoire et doit être un entier."}), 400
    departement_id = int(dept_id_raw)

    if "file" not in request.files or request.files["file"].filename == "":
        return jsonify({"error": "Aucun fichier fourni."}), 400

    file = request.files["file"]

    try:
        # 1. Sauvegarde fichier + enregistrement BDD (statut = pending)
        doc = create_document(nom, departement_id, file)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la création : {str(e)}"}), 500

    # 2. Vectorisation en arrière-plan (ne bloque pas la réponse HTTP)
    def _vectoriser():
        try:
            vectoriser_document(
                doc_id=doc["id"],
                departement_id=doc["departement_id"],
                chemin_fichier=doc["url"],
                nom=doc["nom"],
            )
            update_statut_vector(doc["id"], "done")
        except Exception as ex:
            print(f"[VectorService] ERREUR vectorisation doc {doc['id']} : {ex}")
            update_statut_vector(doc["id"], "error")

    threading.Thread(target=_vectoriser, daemon=True).start()

    return jsonify({
        "message":        "Document créé. Vectorisation en cours en arrière-plan.",
        "document":       doc,
        "statut_vector":  "pending",
    }), 201


@document_bp.delete("/api/documents/<int:doc_id>")
def remove_document(doc_id: int):
    doc = get_document_by_id(doc_id)
    if not doc:
        return jsonify({"error": "Document introuvable"}), 404

    try:
        # Suppression des vecteurs ChromaDB
        supprimer_vecteurs_document(doc_id, doc["departement_id"])
        # Suppression fichier + BDD
        delete_document(doc_id)
        return jsonify({"message": f"Document {doc_id} supprimé avec succès."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
