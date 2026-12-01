# Serveur RAG (Flask + sentence-transformers + Groq)
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    FLASK_DEBUG=0 \
    HF_HOME=/app/.cache/huggingface

WORKDIR /app

# Dépendances (torch en version CPU pour éviter plusieurs Go de librairies CUDA)
COPY requirements.txt .
RUN pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

# Pré-télécharger le modèle d'embedding pour un démarrage sans accès à HuggingFace
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY app.py .
COPY static ./static
COPY docs ./docs

EXPOSE 5000

CMD ["python", "app.py"]
