#!/bin/bash

# SCRIPT DE SETUP RAPIDE - QuizTech Backend

set -e

echo "Configuration de l'environnement QuizTech Backend..."
echo ""

#  Docker est installé ?
if ! command -v docker &> /dev/null; then
    echo "ERREUR: Docker n'est pas installé. Veuillez installer Docker pour continuer."
    echo "   Documentation: https://docs.docker.com/get-docker/"
    exit 1
fi

# Docker Compose est disponible ?
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "ERREUR: Docker Compose n'est pas disponible. Veuillez installer Docker Compose."
    exit 1
fi

echo "OK: Docker détecté"

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    echo "Création du fichier .env avec la configuration de démo..."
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
    echo "OK: Fichier .env créé avec succès"
else
    echo "INFO: Le fichier .env existe déjà, aucune modification effectuée"
fi

echo ""
echo "Vérification du port 8000..."

# Vérifier si le port 8000 est déjà utilisé
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "ATTENTION: Le port 8000 est déjà utilisé. Tentative d'arrêt des conteneurs existants..."
    
    # Essayer d'arrêter les conteneurs Docker sur le port 8000
    if command -v docker-compose &> /dev/null; then
        docker-compose down 2>/dev/null || true
    else
        docker compose down 2>/dev/null || true
    fi
    
    # Vérifier à nouveau si le port est libre
    sleep 2
    if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "ERREUR: Impossible de libérer le port 8000. Veuillez arrêter manuellement le processus :"
        echo "   Processus utilisant le port 8000 :"
        lsof -Pi :8000 -sTCP:LISTEN
        echo ""
        echo "   Pour l'arrêter : kill -9 \$(lsof -ti :8000)"
        exit 1
    else
        echo "OK: Port 8000 libéré avec succès"
    fi
else
    echo "OK: Port 8000 disponible"
fi

echo ""
echo "Construction et démarrage des conteneurs Docker..."
echo ""

# Construction et démarrage avec Docker Compose
if command -v docker-compose &> /dev/null; then
    DOCKER_CMD="docker-compose"
else
    DOCKER_CMD="docker compose"
fi

# Arrêter les conteneurs existants pour éviter les conflits
$DOCKER_CMD down 2>/dev/null || true

# Construire et démarrer
if ! $DOCKER_CMD up --build -d; then
    echo "ERREUR: Erreur lors du démarrage des conteneurs"
    echo "Logs d'erreur :"
    $DOCKER_CMD logs
    exit 1
fi

echo ""
echo "Vérification du démarrage de l'API..."

# Attendre que l'API soit prête (max 60 secondes)
MAX_ATTEMPTS=60
ATTEMPT=1

while [ $ATTEMPT -le $MAX_ATTEMPTS ]; do
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health | grep -q "200"; then
        echo "OK: API démarrée et fonctionnelle !"
        break
    else
        if [ $ATTEMPT -eq 1 ]; then
            echo "INFO: Attente du démarrage de l'API..."
        fi
        
        # Afficher un point toutes les 5 secondes
        if [ $((ATTEMPT % 5)) -eq 0 ]; then
            echo -n "."
        fi
        
        sleep 1
        ATTEMPT=$((ATTEMPT + 1))
    fi
done

echo ""

if [ $ATTEMPT -gt $MAX_ATTEMPTS ]; then
    echo "ERREUR: L'API n'a pas réussi à démarrer dans les temps"
    echo ""
    echo "DIAGNOSTIC:"
    echo "Status des conteneurs :"
    $DOCKER_CMD ps
    echo ""
    echo "Logs de l'API :"
    $DOCKER_CMD logs api
    echo ""
    echo "SUGGESTIONS:"
    echo "  - Vérifiez les logs : $DOCKER_CMD logs api"
    echo "  - Redémarrez : $DOCKER_CMD restart"
    echo "  - Reset complet : $DOCKER_CMD down && $DOCKER_CMD up --build"
    exit 1
fi

# Vérifications finales
echo "Vérifications finales..."

# Test de l'endpoint de santé
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo "OK: Health check réussi"
else
    echo "ATTENTION: Health check inattendu : $HEALTH_RESPONSE"
fi

# Test de l'endpoint de documentation
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs | grep -q "200"; then
    echo "OK: Documentation accessible"
else
    echo "ATTENTION: Documentation non accessible"
fi

# Status des conteneurs
CONTAINER_STATUS=$(docker ps --filter "name=quizztech-api-dev" --format "{{.Status}}")
if echo "$CONTAINER_STATUS" | grep -q "Up"; then
    echo "OK: Conteneur en fonctionnement"
else
    echo "ATTENTION: Problème avec le conteneur : $CONTAINER_STATUS"
fi

echo ""
echo "SUCCESS: Configuration terminée avec succès !"
echo ""
echo "L'API est maintenant accessible sur :"
echo "  - API : http://localhost:8000"
echo "  - Documentation : http://localhost:8000/docs"
echo "  - Santé : http://localhost:8000/health"
