#!/bin/bash
# Script de nettoyage des résultats de simulation - Version améliorée

echo "🧹 Nettoyage des résultats de simulation..."

# Supprimer tous les dossiers de résultats de simulation
SIMULATION_DIRS=(
    "simulation_results"
    "simulation_results_minimal"
    "simulation_results_standard" 
    "simulation_results_comprehensive"
    "simulation_results_advanced"
    "simulation_results_production"
)

for dir in "${SIMULATION_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        rm -rf "$dir"
        echo "✅ Dossier $dir supprimé"
    fi
done

# Supprimer les dossiers logs s'ils existent
if [ -d "logs" ]; then
    rm -rf logs
    echo "✅ Dossier logs supprimé"
fi

# Supprimer les fichiers temporaires éventuels (avec vérification correcte)
if ls *.json 1> /dev/null 2>&1; then
    rm -f *.json
    echo "✅ Fichiers JSON temporaires supprimés"
fi

if ls *.csv 1> /dev/null 2>&1; then
    rm -f *.csv
    echo "✅ Fichiers CSV temporaires supprimés"
fi

if ls *.png 1> /dev/null 2>&1; then
    rm -f *.png
    echo "✅ Graphiques temporaires supprimés"
fi

# Supprimer les fichiers de cache Python
if ls __pycache__ 1> /dev/null 2>&1; then
    rm -rf __pycache__
    echo "✅ Cache Python supprimé"
fi

if ls *.pyc 1> /dev/null 2>&1; then
    rm -f *.pyc
    echo "✅ Fichiers .pyc supprimés"
fi

echo "🎯 Nettoyage terminé ! Prêt pour une nouvelle simulation."