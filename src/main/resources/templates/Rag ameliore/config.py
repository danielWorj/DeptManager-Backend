import os
from pathlib import Path

# ── Base de données MySQL ──────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST",     "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER",     "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME",     "deptmanagerdb"),   # ← corrigé
}

# ── Groq LLM ──────────────────────────────────────────────────────────────────
GROQ_API_KEY  = os.getenv("GROQ_API_KEY", "")  # A definir dans l'environnement (jamais dans le code)
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
CHAT_MODEL    = "llama-3.3-70b-versatile"

# ── Fichiers & Embeddings ──────────────────────────────────────────────────────
BASE_DIR       = Path(__file__).parent
DOCS_DIR       = BASE_DIR / "docs"
CHROMA_DIR     = str(BASE_DIR / "chroma_db")
EMBED_MODEL    = "all-MiniLM-L6-v2"

CHUNK_SIZE     = 500
CHUNK_OVERLAP  = 80
TOP_K          = 4

ALLOWED_EXTENSIONS = {"pdf"}