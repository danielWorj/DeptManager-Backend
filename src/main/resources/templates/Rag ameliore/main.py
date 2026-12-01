"""
main.py
--------
Point d'entrée de l'application.

Usage :
  python main.py              → lance le serveur Flask
  python main.py --test       → lance les tests API (serveur doit tourner)
"""

import sys
import json
import requests

BASE_URL = "http://localhost:5000"


# ══════════════════════════════════════════════════════════════════════════════
#  SERVEUR
# ══════════════════════════════════════════════════════════════════════════════

def run_server():
    from app import create_app
    app = create_app()
    print("=" * 60)
    print("  RAG Faculté — Serveur démarré")
    print(f"  Interface : {BASE_URL}")
    print(f"  API docs  : voir README.md")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5000)


# ══════════════════════════════════════════════════════════════════════════════
#  CLIENT DE TEST
# ══════════════════════════════════════════════════════════════════════════════

def _print_json(label: str, data):
    print(f"\n{'─' * 50}")
    print(f"  {label}")
    print("─" * 50)
    print(json.dumps(data, indent=2, ensure_ascii=False))


def test_api():
    print("\n🔍 Tests de l'API RAG Faculté")
    print("=" * 50)

    # ── 1. Lister les départements ─────────────────────────────────────────
    print("\n[1] GET /api/departements")
    r = requests.get(f"{BASE_URL}/api/departements")
    depts = r.json()
    _print_json("Départements", depts)

    if not depts:
        print("\n⚠️  Aucun département trouvé. Vérifiez votre base MySQL.")
        return

    dept_id = depts[0]["id"]
    dept_nom = depts[0]["intitule"]
    print(f"\n→ Utilisation du département : [{dept_id}] {dept_nom}")

    # ── 2. Lister les documents d'un département ───────────────────────────
    print(f"\n[2] GET /api/departements/{dept_id}/documents")
    r = requests.get(f"{BASE_URL}/api/departements/{dept_id}/documents")
    _print_json(f"Documents du département {dept_id}", r.json())

    # ── 3. Upload d'un document PDF de test ────────────────────────────────
    print(f"\n[3] POST /api/documents  (upload PDF de test)")
    # Création d'un PDF minimal pour le test
    try:
        import fitz
        test_pdf_path = "/tmp/test_doc.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text(
            (50, 100),
            (
                "Ce document est un test pour le système RAG de la faculté.\n"
                "Il contient des informations sur les modules du département.\n"
                "Le module INF101 introduit la programmation en Python.\n"
                "Le module INF202 couvre les structures de données avancées.\n"
                "Les prérequis pour INF202 sont : INF101 et MAT101."
            ),
            fontsize=12,
        )
        doc.save(test_pdf_path)
        doc.close()

        with open(test_pdf_path, "rb") as f:
            r = requests.post(
                f"{BASE_URL}/api/documents",
                data={"nom": "Document_Test_RAG", "departement_id": dept_id},
                files={"file": ("test_doc.pdf", f, "application/pdf")},
            )
        upload_result = r.json()
        _print_json("Résultat upload", upload_result)
        doc_id = upload_result.get("document", {}).get("id")
    except Exception as e:
        print(f"  ⚠️  Upload ignoré : {e}")
        doc_id = None

    # ── 4. Stats ChromaDB du département ──────────────────────────────────
    print(f"\n[4] GET /api/departements/{dept_id}/stats")
    r = requests.get(f"{BASE_URL}/api/departements/{dept_id}/stats")
    _print_json("Stats vectorisation", r.json())

    # ── 5. Requête RAG ─────────────────────────────────────────────────────
    import time
    print("\n[5] POST /api/query  (attente 3s que la vectorisation se termine...)")
    time.sleep(3)

    question = "Quels sont les prérequis pour le module INF202 ?"
    r = requests.post(
        f"{BASE_URL}/api/query",
        json={"question": question, "departement_id": dept_id},
    )
    _print_json(f"RAG — Question : {question}", r.json())

    # ── 6. Supprimer le document de test ──────────────────────────────────
    if doc_id:
        print(f"\n[6] DELETE /api/documents/{doc_id}")
        r = requests.delete(f"{BASE_URL}/api/documents/{doc_id}")
        _print_json("Suppression", r.json())

    print("\n✅ Tests terminés.\n")


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRÉE
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    if "--test" in sys.argv:
        test_api()
    else:
        run_server()
