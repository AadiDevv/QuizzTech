#!/bin/bash
# Script d'installation des dépendances pour la simulation Elo

echo "🔧 Installation des dépendances pour la simulation Elo..."

# Vérifier si pip3 est disponible
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Installer matplotlib pour les graphiques
echo "📊 Installation de matplotlib..."
pip3 install matplotlib --user

# Installer numpy (optionnel, pour de meilleures performances)
echo "🔢 Installation de numpy..."
pip3 install numpy --user

echo "✅ Installation terminée !"
echo "🚀 Vous pouvez maintenant lancer: python3 domain_elo_simulation.py"