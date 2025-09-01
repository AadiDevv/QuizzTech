# =============================================================================
# DOCKERFILE OPTIMISÉ POUR RAILWAY
# =============================================================================

# Image de base Python 3.11 optimisée
FROM python:3.11-slim

# Installation des dépendances système nécessaires
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        gcc \
        postgresql-client && \
    rm -rf /var/lib/apt/lists/*

# Création de l'utilisateur non-root pour la sécurité
RUN useradd --create-home --shell /bin/bash app

WORKDIR /app

# Copie et installation des dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code source
COPY src/ src/
COPY migrate.py .

# Création du dossier uploads
RUN mkdir -p uploads/profile_images && \
    chown -R app:app /app

# Changement vers l'utilisateur non-root
USER app

# Variables d'environnement par défaut
ENV PORT=8000
ENV HOST=0.0.0.0
ENV PYTHONPATH=/app/src

# Exposition du port
EXPOSE 8000

# Script de démarrage avec migration automatique
COPY --chown=app:app start.sh .
RUN chmod +x start.sh

# Commande de démarrage
CMD ["./start.sh"]
