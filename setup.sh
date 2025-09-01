#!/bin/bash

# =============================================================================
# SCRIPT DE SETUP AUTOMATIQUE
# =============================================================================

echo "🚀 Configuration automatique du projet..."

# Vérifier que Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 n'est pas installé!"
    exit 1
fi

# Aller dans le dossier backend
cd backend

# Créer l'environnement virtuel s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
else
    echo "✅ Environnement virtuel déjà existant"
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances
echo "📚 Installation des dépendances..."
pip install -r requirements.txt

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    echo "📝 Création du fichier .env..."
    cp env.example .env
    echo "⚠️  N'oubliez pas de configurer vos variables dans .env !"
else
    echo "✅ Fichier .env déjà existant"
fi

echo "🎉 Setup terminé !"
echo "💡 Pour activer l'environnement virtuel : source venv/bin/activate"
echo "🚀 Pour lancer l'API : uvicorn src.main:app --reload"
