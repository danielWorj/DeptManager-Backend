"""
document_service.py
--------------------
Table utilisée : `documentrag`  (nom, url, departement_id, statut_vector)
Aucun conflit avec la table `document` de Java.
"""

from pathlib import Path
from datetime import datetime

from db import get_connection
from config import DOCS_DIR, ALLOWED_EXTENSIONS


# ── Helpers ───────────────────────────────────────────────────────────────────

def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def _dept_dir(departement_id: int) -> Path:
    d = DOCS_DIR / str(departement_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


# ── Département (lecture seule — géré par Java) ───────────────────────────────

def get_all_departements() -> list[dict]:
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, abreviation, intitule, description,
               mot_chef, nom_chef, admission
        FROM departement
        ORDER BY intitule
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def get_departement_by_id(dept_id: int) -> dict | None:
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM departement WHERE id = %s", (dept_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── Documents RAG ─────────────────────────────────────────────────────────────

def create_document(nom: str, departement_id: int, file_storage) -> dict:
    # 1. Validations
    if not _allowed(file_storage.filename):
        raise ValueError("Seuls les fichiers PDF sont acceptés.")
    if not get_departement_by_id(departement_id):
        raise ValueError(f"Département {departement_id} introuvable.")

    # 2. Sauvegarde physique
    safe_nom  = nom.replace(" ", "_").replace("/", "-")
    filename  = f"{safe_nom}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    dest_path = _dept_dir(departement_id) / filename
    file_storage.save(str(dest_path))

    # 3. Insertion dans documentrag
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO documentrag (nom, url, departement_id, statut_vector)
        VALUES (%s, %s, %s, 'pending')
        """,
        (nom, str(dest_path), departement_id),
    )
    conn.commit()
    doc_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return get_document_by_id(doc_id)


def get_document_by_id(doc_id: int) -> dict | None:
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            dr.*,
            dep.intitule    AS departement_nom,
            dep.abreviation AS departement_abrev
        FROM documentrag dr
        JOIN departement dep ON dr.departement_id = dep.id
        WHERE dr.id = %s
    """, (doc_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row and row.get("date_upload"):
        row["date_upload"] = row["date_upload"].isoformat()
    return row


def get_documents_by_departement(departement_id: int) -> list[dict]:
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            dr.*,
            dep.intitule    AS departement_nom,
            dep.abreviation AS departement_abrev
        FROM documentrag dr
        JOIN departement dep ON dr.departement_id = dep.id
        WHERE dr.departement_id = %s
        ORDER BY dr.date_upload DESC
    """, (departement_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for r in rows:
        if r.get("date_upload"):
            r["date_upload"] = r["date_upload"].isoformat()
    return rows


def get_all_documents() -> list[dict]:
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            dr.*,
            dep.intitule    AS departement_nom,
            dep.abreviation AS departement_abrev
        FROM documentrag dr
        JOIN departement dep ON dr.departement_id = dep.id
        ORDER BY dr.departement_id, dr.date_upload DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for r in rows:
        if r.get("date_upload"):
            r["date_upload"] = r["date_upload"].isoformat()
    return rows


def delete_document(doc_id: int) -> bool:
    doc = get_document_by_id(doc_id)
    if not doc:
        return False
    path = Path(doc["url"])
    if path.exists():
        path.unlink()
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documentrag WHERE id = %s", (doc_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return True


def update_statut_vector(doc_id: int, statut: str) -> None:
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE documentrag SET statut_vector = %s WHERE id = %s",
        (statut, doc_id),
    )
    conn.commit()
    cursor.close()
    conn.close()