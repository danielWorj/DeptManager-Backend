# RAG Faculté

Système de questions-réponses intelligent sur des documents PDF,
organisé par département académique.

---

## Structure du projet

```
rag_faculte/
├── services/
│   ├── document_service.py   # CRUD MySQL + gestion fichiers
│   ├── vector_service.py     # Vectorisation ChromaDB
│   └── rag_service.py        # Pipeline RAG + Groq LLM
├── routes/
│   ├── document_routes.py    # Endpoints documents & départements
│   └── rag_routes.py         # Endpoint questions
├── static/
│   └── index.html            # Interface web
├── docs/                     # PDFs stockés (auto-créé)
├── chroma_db/                # Index vectoriel (auto-créé)
├── config.py                 # Configuration centralisée
├── db.py                     # Connexion MySQL (pool)
├── app.py                    # Création Flask + blueprints
├── main.py                   # Lancement & client de test
└── requirements.txt
```

---

## Prérequis

- Python 3.10+
- MySQL avec la base `documents` et la table `departement` existante
- Clé API Groq (gratuite sur console.groq.com)

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Configuration

Modifiez `config.py` ou définissez des variables d'environnement :

```bash
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=votre_mot_de_passe
export DB_NAME=documents
export GROQ_API_KEY=gsk_...
```

---

## Lancement

```bash
# Démarrer le serveur
python main.py

# Lancer les tests API (serveur doit être démarré dans un autre terminal)
python main.py --test
```

L'interface est accessible sur : http://localhost:5000

---

## API Reference

### Départements

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/departements` | Liste tous les départements |
| GET | `/api/departements/{id}/documents` | Documents d'un département |
| GET | `/api/departements/{id}/stats` | Stats ChromaDB du département |

### Documents

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/documents` | Tous les documents |
| GET | `/api/documents/{id}` | Un document |
| POST | `/api/documents` | Upload + vectorisation (multipart/form-data) |
| DELETE | `/api/documents/{id}` | Supprime document + vecteurs |

**POST /api/documents** — Corps multipart :
```
nom            : string  (nom lisible du document)
departement_id : int
file           : fichier PDF
```

### RAG

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/query` | Poser une question |

**POST /api/query** — Corps JSON :
```json
{
  "question":       "Quels sont les prérequis du module X ?",
  "departement_id": 2
}
```

**Réponse :**
```json
{
  "answer": "...",
  "sources": [
    { "nom": "Syllabus_L1", "page": 3, "score": 0.87 }
  ]
}
```

---

## Architecture ChromaDB

Une collection `dept_{id}` par département :
- Les questions RAG interrogent **uniquement** la collection du département sélectionné
- Aucune fuite d'information entre départements

---

## Notes importantes

- La table `departement` est gérée par l'application Java — Python ne l'écrit jamais
- La vectorisation se fait en **arrière-plan** après l'upload (statut `pending` → `done`)
- Les PDFs sont stockés dans `docs/{departement_id}/`
