import os
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import fitz
import numpy as np
import requests
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()  # Charge un fichier .env local (non versionne) s'il existe

app = Flask(__name__, static_folder="static")
CORS(app)

# ── Config ────────────────────────────────────────────────────────────────────
GROQ_API_KEY  = os.getenv("GROQ_API_KEY", "")
if not GROQ_API_KEY:
    print("[WARN] GROQ_API_KEY non definie : les questions au LLM echoueront.")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
CHAT_MODEL    = "llama-3.3-70b-versatile"

DOCS_DIR      = Path("docs")
CHUNK_SIZE    = 500
CHUNK_OVERLAP = 80
TOP_K         = 4

print("Chargement du modele d'embedding...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
print("Modele pret.")

vector_store: list[dict] = []

# ─── PDF ─────────────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: Path) -> list[dict]:
    doc = fitz.open(str(pdf_path))
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text().strip()
        if text:
            pages.append({"text": text, "source": pdf_path.name, "page": i + 1})
    return pages

def chunk_text(text: str) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks

# ─── Embeddings ───────────────────────────────────────────────────────────────

def get_embedding(text: str) -> list[float]:
    return embedder.encode(text).tolist()

def cosine_similarity(a, b) -> float:
    va, vb = np.array(a), np.array(b)
    norm = np.linalg.norm(va) * np.linalg.norm(vb)
    return float(np.dot(va, vb) / norm) if norm else 0.0

def retrieve(query_emb: list[float]) -> list[dict]:
    scored = [{**c, "score": cosine_similarity(query_emb, c["embedding"])} for c in vector_store]
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:TOP_K]

# ─── Indexation automatique au démarrage ─────────────────────────────────────

def auto_index():
    global vector_store
    vector_store = []
    DOCS_DIR.mkdir(exist_ok=True)
    pdf_files = list(DOCS_DIR.glob("*.pdf"))

    if not pdf_files:
        print("[WARN] Aucun PDF trouve dans le dossier docs/. La recherche sera vide.")
        return

    print(f"[INFO] Indexation de {len(pdf_files)} fichier(s) PDF...")
    total_chunks = 0
    for pdf_path in pdf_files:
        for page in extract_text_from_pdf(pdf_path):
            for chunk in chunk_text(page["text"]):
                if chunk.strip():
                    vector_store.append({
                        "text": chunk,
                        "embedding": get_embedding(chunk),
                        "source": page["source"],
                        "page": page["page"],
                    })
                    total_chunks += 1
        print(f"  ✓ {pdf_path.name}")

    print(f"[INFO] Indexation terminee : {total_chunks} segments prets.")

# ─── LLM via Groq ─────────────────────────────────────────────────────────────

def ask_groq(question: str, context: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    messages = [
        {
            "role": "system",
            "content": (
                "Tu es un assistant expert. Reponds en te basant UNIQUEMENT sur le contexte fourni. "
                "Si la reponse n est pas dans le contexte, dis-le clairement. "
                "Sois precis et concis."
            ),
        },
        {
            "role": "user",
            "content": f"Contexte :\n---\n{context}\n---\n\nQuestion : {question}",
        },
    ]
    resp = requests.post(
        f"{GROQ_BASE_URL}/chat/completions",
        headers=headers,
        json={"model": CHAT_MODEL, "messages": messages, "max_tokens": 1024},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

# ─── Routes Flask ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/query", methods=["POST"])
def query():
    body = request.get_json(force=True)
    question = (body.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Champ question manquant"}), 400
    if not vector_store:
        return jsonify({"error": "Aucun document indexe. Ajoutez des PDFs dans le dossier docs/ et relancez le serveur."}), 400

    top_chunks = retrieve(get_embedding(question))
    context = "\n\n".join(f"[{c['source']} - p.{c['page']}]\n{c['text']}" for c in top_chunks)
    answer = ask_groq(question, context)
    return jsonify({
        "answer": answer,
        "sources": [{"source": c["source"], "page": c["page"], "score": round(c["score"], 4)} for c in top_chunks],
    })

# ─── Lancement ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    auto_index()
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1", port=5000, host="0.0.0.0")