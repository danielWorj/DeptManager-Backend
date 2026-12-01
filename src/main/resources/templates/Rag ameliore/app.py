"""
app.py
-------
Création et configuration de l'application Flask.
Enregistrement des blueprints.
"""

from flask import Flask, send_from_directory
from flask_cors import CORS

from db import init_db
from routes.document_routes import document_bp
from routes.rag_routes import rag_bp


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static")
    CORS(app)

    # Initialisation de la table `document` si elle n'existe pas
    init_db()

    # Blueprints
    app.register_blueprint(document_bp)
    app.register_blueprint(rag_bp)

    # Serve le frontend
    @app.get("/")
    def index():
        return send_from_directory("static", "index.html")

    return app
