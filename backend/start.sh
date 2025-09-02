#!/bin/bash

# =============================================================================
# SCRIPT DE DÉMARRAGE RAILWAY
# =============================================================================

set -e

echo "🚀 Démarrage de l'application..."

# Vérifier les variables d'environnement critiques
git pullif [ -z "$DB_URL" ] && [ -z "$DATABASE_URL" ]; then
    echo "❌ Variables DB_URL ou DATABASE_URL non définies!"
    exit 1
fi

# Exporter DB_URL pour compatibilité (priorité à DB_URL, sinon DATABASE_URL)
if [ -z "$DB_URL" ]; then
    export DB_URL="$DATABASE_URL"
    echo "📊 Utilisation de DATABASE_URL comme DB_URL"
else
    echo "📊 Utilisation de DB_URL existant"
fi

# Exécuter les migrations
echo "🔄 Exécution des migrations..."
python migrate.py

# Démarrer l'application
echo "🎯 Démarrage de l'API FastAPI..."
exec uvicorn src.main:app --host 0.0.0.0 --port $PORT --workers 1
