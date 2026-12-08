"""Application Flask simple pour le pipeline CI/CD Jenkins."""
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    """Page d'accueil : message JSON de bienvenue."""
    return jsonify({"message": "Bienvenue sur l'application Flask CI/CD"})


@app.get("/health")
def health():
    """Endpoint de sante utilise par l'etape Verify du pipeline."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    # Ecoute sur toutes les interfaces, requis dans un conteneur Docker.
    app.run(host="0.0.0.0", port=5000)
