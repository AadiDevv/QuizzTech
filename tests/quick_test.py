#!/usr/bin/env python3
"""
SCRIPT DE TEST RAPIDE - Configurations prédéfinies

Lance des tests avec différentes configurations pour validation rapide.
"""

import os
import sys
import subprocess
from pathlib import Path

# Configurations prédéfinies
QUICK_CONFIGS = {
    "minimal": {
        "users_per_profile": 1,
        "attempts_per_user": 10,
        "description": "Test minimal rapide (1-2 min)"
    },
    "standard": {
        "users_per_profile": 2,
        "attempts_per_user": 20,
        "description": "Test standard (2-3 min)"
    },
    "complet": {
        "users_per_profile": 3,
        "attempts_per_user": 40,
        "description": "Test complet comme défini (5-10 min)"
    },
    "stress": {
        "users_per_profile": 5,
        "attempts_per_user": 100,
        "description": "Test de stress (15-20 min)"
    }
}

def update_config_in_file(config_name: str):
    """Met à jour la configuration dans le fichier de simulation"""
    script_path = Path(__file__).parent / "domain_elo_simulation.py"
    
    if not script_path.exists():
        print(f"❌ Fichier de simulation non trouvé: {script_path}")
        return False
    
    config = QUICK_CONFIGS[config_name]
    
    # Lire le fichier
    with open(script_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remplacer les valeurs dans SIMULATION_CONFIG
    lines = content.split('\n')
    in_simulation_config = False
    
    for i, line in enumerate(lines):
        if 'SIMULATION_CONFIG = {' in line:
            in_simulation_config = True
        elif in_simulation_config and '}' in line and not line.strip().startswith('"'):
            in_simulation_config = False
        elif in_simulation_config:
            if '"users_per_profile"' in line:
                lines[i] = f'    "users_per_profile": {config["users_per_profile"]},'
            elif '"attempts_per_user"' in line:
                lines[i] = f'    "attempts_per_user": {config["attempts_per_user"]},'
    
    # Écrire le fichier modifié
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    print(f"✅ Configuration '{config_name}' appliquée:")
    print(f"   • {config['users_per_profile']} utilisateurs par profil")
    print(f"   • {config['attempts_per_user']} tentatives par utilisateur")
    print(f"   • {config['description']}")
    
    return True

def run_simulation():
    """Lance la simulation"""
    print(f"\n🚀 Lancement de la simulation...")
    
    try:
        result = subprocess.run(
            [sys.executable, "domain_elo_simulation.py"],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ Simulation terminée avec succès !")
            return True
        else:
            print(f"\n❌ Erreur lors de la simulation (code: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"\n❌ Erreur lors du lancement: {e}")
        return False

def main():
    """Fonction principale"""
    print("🎮 TESTS RAPIDES - SIMULATEUR ELO")
    print("=" * 50)
    
    print("Configurations disponibles:")
    for name, config in QUICK_CONFIGS.items():
        print(f"  {name}: {config['description']}")
    
    print(f"\nChoisissez une configuration:")
    for i, (name, config) in enumerate(QUICK_CONFIGS.items(), 1):
        print(f"  {i}. {name} - {config['description']}")
    
    try:
        choice = input(f"\nVotre choix (1-{len(QUICK_CONFIGS)}) ou nom direct: ").strip()
        
        # Conversion numérique ou nom direct
        if choice.isdigit():
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(QUICK_CONFIGS):
                config_name = list(QUICK_CONFIGS.keys())[choice_idx]
            else:
                print("❌ Choix invalide")
                return 1
        elif choice in QUICK_CONFIGS:
            config_name = choice
        else:
            print("❌ Configuration inconnue")
            return 1
        
        # Appliquer la configuration et lancer
        if update_config_in_file(config_name):
            success = run_simulation()
            
            if success:
                print(f"\n📊 Résultats disponibles dans: tests/simulation_results/")
                return 0
            else:
                return 1
        else:
            return 1
            
    except KeyboardInterrupt:
        print(f"\n❌ Annulé par l'utilisateur")
        return 1
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())