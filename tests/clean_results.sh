#!/bin/bash
# Script de nettoyage des résultats de simulation

echo "🧹 Nettoyage des résultats de simulation..."

# Supprimer le dossier de résultats s'il existe
if [ -d "simulation_results" ]; then
    rm -rf simulation_results
    echo "✅ Dossier simulation_results supprimé"
else
    echo "ℹ️  Aucun dossier simulation_results trouvé"
fi

# Supprimer les fichiers temporaires éventuels
if [ -f "*.json" ]; then
    rm -f *.json
    echo "✅ Fichiers JSON temporaires supprimés"
fi

if [ -f "*.csv" ]; then
    rm -f *.csv
    echo "✅ Fichiers CSV temporaires supprimés"
fi

if [ -f "*.png" ]; then
    rm -f *.png
    echo "✅ Graphiques temporaires supprimés"
fi

echo "🎯 Nettoyage terminé ! Prêt pour une nouvelle simulation."