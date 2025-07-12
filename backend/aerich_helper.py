#!/usr/bin/env python3
"""
🔧 Aerich Helper - Utilitaire pour gérer les migrations Tortoise ORM
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Exécute une commande avec gestion d'erreurs"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - Succès!")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"❌ {description} - Erreur!")
            if result.stderr:
                print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Erreur lors de l'exécution: {e}")
        return False
    return True


def check_config():
    """Vérifie que la configuration Aerich est correcte"""
    print("🔍 Vérification de la configuration...")
    
    # Vérifier pyproject.toml
    config_file = Path("pyproject.toml")
    if not config_file.exists():
        print("❌ pyproject.toml non trouvé!")
        return False
    
    with open(config_file, 'r') as f:
        content = f.read()
        if "tortoise_orm" not in content:
            print("❌ Configuration Aerich manquante dans pyproject.toml!")
            return False
    
    # Vérifier que les modèles existent
    models_file = Path("src/infrastructure/models/tortoise_models.py")
    if not models_file.exists():
        print("❌ Fichier des modèles non trouvé!")
        return False
    
    print("✅ Configuration valide!")
    return True


def create_migration(message="update"):
    """Crée une nouvelle migration"""
    if not check_config():
        return False
    
    return run_command(f"aerich migrate --name {message}", f"Création de la migration '{message}'")


def apply_migrations():
    """Applique les migrations en attente"""
    return run_command("aerich upgrade", "Application des migrations")


def show_status():
    """Affiche le statut des migrations"""
    return run_command("aerich heads", "Affichage du statut des migrations")


def init_fresh():
    """Initialise Aerich depuis zéro (⚠️ DANGER: supprime les migrations existantes)"""
    print("⚠️  ATTENTION: Cette opération va supprimer toutes les migrations existantes!")
    confirm = input("Êtes-vous sûr ? (tapez 'OUI' pour confirmer): ")
    
    if confirm != "OUI":
        print("❌ Opération annulée")
        return False
    
    # Supprimer le dossier migrations
    if Path("migrations").exists():
        run_command("rm -rf migrations", "Suppression des migrations existantes")
    
    # Réinitialiser Aerich
    return run_command("aerich init-db", "Initialisation d'Aerich")


def main():
    """Menu principal"""
    if len(sys.argv) < 2:
        print("""
🔧 Aerich Helper - Utilitaire pour gérer les migrations Tortoise ORM

Usage:
    python aerich_helper.py <commande> [options]

Commandes disponibles:
    check       - Vérifier la configuration
    migrate     - Créer une nouvelle migration (ajouter --name <nom> pour personnaliser)
    upgrade     - Appliquer les migrations
    status      - Afficher le statut des migrations
    init-fresh  - Réinitialiser Aerich (⚠️ DANGER: supprime tout!)

Exemples:
    python aerich_helper.py check
    python aerich_helper.py migrate
    python aerich_helper.py migrate --name "add_user_profile"
    python aerich_helper.py upgrade
    python aerich_helper.py status
        """)
        return
    
    command = sys.argv[1]
    
    if command == "check":
        check_config()
    elif command == "migrate":
        message = "update"
        if len(sys.argv) > 2 and sys.argv[2] == "--name" and len(sys.argv) > 3:
            message = sys.argv[3]
        create_migration(message)
    elif command == "upgrade":
        apply_migrations()
    elif command == "status":
        show_status()
    elif command == "init-fresh":
        init_fresh()
    else:
        print(f"❌ Commande inconnue: {command}")
        print("Utilisez 'python aerich_helper.py' pour voir l'aide")


if __name__ == "__main__":
    main() 