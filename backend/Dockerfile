FROM python:3.11-slim

# Installation des dépendances système nécessaires
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copie et installation des dépendances Python
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code source uniquement
COPY backend/src/ src/
COPY backend/migrate.py .

# Variables d'environnement par défaut
ENV PORT=8000
ENV HOST=0.0.0.0
ENV PYTHONPATH=/app/src

# Exposition du port
EXPOSE 8000

# Commande de démarrage
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
