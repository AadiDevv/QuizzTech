#!/bin/bash

# SCRIPT DE SETUP RAPIDE - QuizTech Backend

set -e

echo "🎯 Configuration de l'environnement QuizTech Backend..."
echo ""

#  Docker est installé ?
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez installer Docker pour continuer."
    echo "   👉 https://docs.docker.com/get-docker/"
    exit 1
fi

# Docker Compose est disponible ?
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose n'est pas disponible. Veuillez installer Docker Compose."
    exit 1
fi

echo "✅ Docker détecté"

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    echo "📝 Création du fichier .env avec la configuration de démo..."
    cat > .env << 'EOF'

# =============================================================================
# ENVIRONNEMENT DE DEMO - QuizTech Backend
# Ces valeurs permettent de tester l'application rapidement

#  Clé API Quiz (valeur de démo - fonctionnelle)
QUIZ_API_KEY=wUaYPKWBAJklr8Wr3vleS6Hlg2gmeKZbIqaYfaOo

# BDD PostgreSQL (environnement de démo partagé)
DB_URL=postgres://QuizTech_owner:npg_YXcL4FM1SkPA@ep-dry-recipe-a8hht27i-pooler.eastus2.azure.neon.tech/QuizTech?sslmode=require

# Mode
DEBUG=True

API_TITLE=Quiz API - Demo Environment

# Config Docker
PORT=8000
HOST=0.0.0.0
PYTHON_ENV=development
EOF
    echo "> Fichier .env créé avec succès"
else
    echo "> Le fichier .env existe déjà, aucune modification effectuée"
fi

echo ""
echo "> Construction et démarrage des conteneurs Docker..."
echo ""

# Construction et démarrage avec Docker Compose
if command -v docker-compose &> /dev/null; then
    docker-compose up --build -d
else
    docker compose up --build -d
fi

echo ""
echo " > Configuration terminée avec succès !"
echo ""
echo " > L'API est maintenant accessible sur : http://localhost:8000"
echo " > Documentation interactive : http://localhost:8000/docs"
echo " > Santé de l'API : http://localhost:8000/health"
