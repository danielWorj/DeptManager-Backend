"""
vector_service.py
------------------
Responsabilités :
  - Extraire le texte d'un PDF page par page (PyMuPDF)
  - Découper en chunks avec chevauchement
  - Générer les embeddings (SentenceTransformer)
  - Stocker dans ChromaDB — UNE collection par département (dept_{id})
  - Supprimer les vecteurs d'un document lors de sa suppression
"""

import threading
from pathlib import Path

import fitz                          # PyMuPDF
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from config import CHROMA_DIR, EMBED_MODEL, CHUNK_SIZE, CHUNK_OVERLAP

# ── Initialisation unique des singletons ──────────────────────────────────────

print("[VectorService] Chargement du modèle d'embedding...")
_embedder = SentenceTransformer(EMBED_MODEL)
print("[VectorService] Modèle prêt.")

_chroma_client = chromadb.PersistentClient(
    path=CHROMA_DIR,
    settings=Settings(anonymized_telemetry=False),
)

_lock = threading.Lock()   # protection en cas d'uploads simultanés


# ── Helpers internes ──────────────────────────────────────────────────────────

def _get_collection(departement_id: int):
    """Retourne (ou crée) la collection ChromaDB du département."""
    name = f"dept_{departement_id}"
    return _chroma_client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


def _extract_pages(pdf_path: str) -> list[dict]:
    """Retourne une liste de {text, page} pour chaque page non vide."""
    doc   = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            pages.append({"text": text, "page": i + 1})
    doc.close()
    return pages


def _chunk_text(text: str) -> list[str]:
    """Découpe un texte en chunks avec chevauchement."""
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start : start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if c.strip()]


# ── API publique ──────────────────────────────────────────────────────────────

def vectoriser_document(doc_id: int, departement_id: int, chemin_fichier: str, nom: str):
    """
    Vectorise un PDF et stocke les chunks dans la collection du département.

    Paramètres
    ----------
    doc_id          : identifiant MySQL du document
    departement_id  : identifiant du département (détermine la collection)
    chemin_fichier  : chemin absolu vers le PDF
    nom             : nom lisible du document (pour les métadonnées)
    """
    pages = _extract_pages(chemin_fichier)
    if not pages:
        raise ValueError(f"Aucun texte extractible dans {chemin_fichier}")

    ids, embeddings, documents, metadatas = [], [], [], []

    for page_info in pages:
        for idx, chunk in enumerate(_chunk_text(page_info["text"])):
            chunk_id = f"doc{doc_id}_p{page_info['page']}_c{idx}"
            emb      = _embedder.encode(chunk).tolist()

            ids.append(chunk_id)
            embeddings.append(emb)
            documents.append(chunk)
            metadatas.append({
                "doc_id":         doc_id,
                "departement_id": departement_id,
                "nom":            nom,
                "page":           page_info["page"],
                "chunk_index":    idx,
            })

    if not ids:
        raise ValueError("Aucun chunk généré — PDF peut-être scanné sans OCR.")

    with _lock:
        collection = _get_collection(departement_id)
        # Upsert pour éviter les doublons en cas de re-vectorisation
        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    print(f"[VectorService] Document {doc_id} — {len(ids)} chunks indexés dans dept_{departement_id}.")


def supprimer_vecteurs_document(doc_id: int, departement_id: int):
    """
    Supprime tous les chunks du document dans la collection du département.
    """
    with _lock:
        collection = _get_collection(departement_id)
        # ChromaDB permet de filtrer par métadonnée
        collection.delete(where={"doc_id": doc_id})
    print(f"[VectorService] Vecteurs du document {doc_id} supprimés de dept_{departement_id}.")


def rechercher(query: str, departement_id: int, top_k: int = 4) -> list[dict]:
    """
    Recherche sémantique dans la collection du département.

    Retourne une liste de chunks triés par similarité décroissante :
    [{"text", "doc_id", "nom", "page", "score"}, ...]
    """
    query_emb  = _embedder.encode(query).tolist()
    collection = _get_collection(departement_id)

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_emb],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i, doc_text in enumerate(results["documents"][0]):
        meta  = results["metadatas"][0][i]
        dist  = results["distances"][0][i]   # distance cosine [0, 2]
        score = round(1 - dist / 2, 4)       # → similarité [0, 1]
        chunks.append({
            "text":   doc_text,
            "doc_id": meta["doc_id"],
            "nom":    meta["nom"],
            "page":   meta["page"],
            "score":  score,
        })

    return chunks


def stats_collection(departement_id: int) -> dict:
    """Retourne le nombre de chunks indexés pour un département."""
    collection = _get_collection(departement_id)
    return {
        "departement_id": departement_id,
        "collection":     f"dept_{departement_id}",
        "nb_chunks":      collection.count(),
    }
