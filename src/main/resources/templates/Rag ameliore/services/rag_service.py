"""
rag_service.py
---------------
Responsabilités :
  - Orchestrer la recherche sémantique (via vector_service)
  - Construire le prompt avec le contexte récupéré
  - Appeler le LLM Groq et retourner la réponse
  - Tout est filtré par département : aucune fuite inter-département
"""

import requests as http_requests

from config import GROQ_API_KEY, GROQ_BASE_URL, CHAT_MODEL, TOP_K
from services.vector_service import rechercher


# ── Prompt système ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Tu es un assistant académique expert au service de la faculté.
Réponds UNIQUEMENT en te basant sur le contexte fourni ci-dessous.
Si la réponse n'est pas dans le contexte, dis clairement :
"Je n'ai pas trouvé d'information sur ce sujet dans les documents de ce département."
Sois précis, structuré et concis. Cite le document source quand c'est pertinent."""


# ── Appel LLM ─────────────────────────────────────────────────────────────────

def _call_groq(question: str, context: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type":  "application/json",
    }
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Contexte extrait des documents du département :\n"
                f"---\n{context}\n---\n\n"
                f"Question : {question}"
            ),
        },
    ]
    resp = http_requests.post(
        f"{GROQ_BASE_URL}/chat/completions",
        headers=headers,
        json={
            "model":      CHAT_MODEL,
            "messages":   messages,
            "max_tokens": 1024,
            "temperature": 0.2,   # réponses factuelles et stables
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


# ── Point d'entrée principal ───────────────────────────────────────────────────

def repondre(question: str, departement_id: int) -> dict:
    """
    Pipeline RAG complet filtré par département.

    Retourne :
    {
        "answer"  : str,
        "sources" : [{"nom", "page", "score"}, ...]
    }
    """
    # 1. Recherche sémantique dans la collection du département uniquement
    chunks = rechercher(question, departement_id, top_k=TOP_K)

    if not chunks:
        return {
            "answer": (
                "Aucun document n'est encore indexé pour ce département. "
                "Veuillez d'abord uploader des documents PDF."
            ),
            "sources": [],
        }

    # 2. Construction du contexte
    context_parts = []
    for c in chunks:
        context_parts.append(
            f"[Document : {c['nom']} — Page {c['page']} | Pertinence : {c['score']}]\n{c['text']}"
        )
    context = "\n\n".join(context_parts)

    # 3. Appel LLM
    answer = _call_groq(question, context)

    # 4. Formatage des sources (dédupliquées par document/page)
    seen    = set()
    sources = []
    for c in chunks:
        key = (c["nom"], c["page"])
        if key not in seen:
            seen.add(key)
            sources.append({
                "nom":   c["nom"],
                "page":  c["page"],
                "score": c["score"],
            })

    return {"answer": answer, "sources": sources}
