#!/usr/bin/env python3
"""
SCRIPT DE TEST RAPIDE - Configurations prédéfinies

Lance des tests avec différentes configurations pour validation rapide.
Supporte maintenant les deux frameworks: classique et avancé.

Version 2.0 - Support multi-framework
"""

import os
import sys
import subprocess
from pathlib import Path

# Simulateurs disponibles
SIMULATORS = {
    "classic": {
        "script": "domain_elo_simulation.py",
        "name": "Simulateur Classique",
        "description": "Framework original avec corrections appliquées"
    },
    "advanced": {
        "script": "advanced_elo_simulator.py", 
        "name": "Simulateur Avancé",
        "description": "Framework Data Engineering avec validation statistique"
    }
}

# Configurations prédéfinies (compatibles avec les deux frameworks)
QUICK_CONFIGS = {
    "minimal": {
        "users_per_profile": 1,
        "attempts_per_user": 15,
        "description": "Test minimal rapide (1-2 min)",
        "advanced_preset": "minimal"
    },
    "standard": {
        "users_per_profile": 2,
        "attempts_per_user": 75,
        "description": "Test standard (2-3 min)",
        "advanced_preset": "standard"
    },
    "complet": {
        "users_per_profile": 3,
        "attempts_per_user": 150,
        "description": "Test complet comme défini (5-10 min)",
        "advanced_preset": "comprehensive"
    },
    "stress": {
        "users_per_profile": 5,
        "attempts_per_user": 300,
        "description": "Test de stress (15-20 min)",
        "advanced_preset": "production"
    }
}

def choose_simulator():
    """Permet de choisir le simulateur à utiliser"""
    print("\n🔬 CHOIX DU SIMULATEUR:")
    print("=" * 50)
    
    for key, sim in SIMULATORS.items():
        print(f"  {key}: {sim['name']}")
        print(f"       {sim['description']}")
    
    while True:
        choice = input(f"\nChoisissez un simulateur (classic/advanced): ").strip().lower()
        if choice in SIMULATORS:
            return choice
        elif choice in ['c', 'cl', 'clas']:
            return 'classic'
        elif choice in ['a', 'adv', 'advanced']:
            return 'advanced'
        else:
            print("❌ Choix invalide. Utilisez 'classic' ou 'advanced'")

def update_classic_config(config_name: str):
    """Met à jour la configuration dans le fichier de simulation classique"""
    script_path = Path(__file__).parent / "domain_elo_simulation.py"
    
    if not script_path.exists():
        print(f"❌ Fichier de simulation classique non trouvé: {script_path}")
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
    
    print(f"✅ Configuration classique '{config_name}' appliquée:")
    print(f"   • {config['users_per_profile']} utilisateurs par profil")
    print(f"   • {config['attempts_per_user']} tentatives par utilisateur")
    print(f"   • {config['description']}")
    
    return True

def run_classic_simulation():
    """Lance la simulation classique"""
    print(f"\n🚀 Lancement de la simulation classique...")
    
    try:
        result = subprocess.run(
            [sys.executable, "domain_elo_simulation.py"],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ Simulation classique terminée avec succès !")
            return True
        else:
            print(f"\n❌ Erreur lors de la simulation classique (code: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"\n❌ Erreur lors du lancement classique: {e}")
        return False

def run_advanced_simulation(config_name: str):
    """Lance la simulation avancée"""
    print(f"\n🔬 Lancement de la simulation avancée...")
    
    advanced_preset = QUICK_CONFIGS[config_name]["advanced_preset"]
    
    try:
        result = subprocess.run(
            [sys.executable, "advanced_elo_simulator.py", advanced_preset],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"\n✅ Simulation avancée terminée avec succès !")
            return True
        else:
            print(f"\n❌ Erreur lors de la simulation avancée (code: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"\n❌ Erreur lors du lancement avancé: {e}")
        return False

def run_comparison_mode():
    """Lance les deux simulateurs en mode comparaison"""
    print(f"\n🔄 MODE COMPARAISON - Lancement des deux simulateurs")
    print("=" * 60)
    
    config_name = "standard"  # Configuration par défaut pour la comparaison
    config = QUICK_CONFIGS[config_name]
    
    print(f"Configuration utilisée: {config_name}")
    print(f"• {config['users_per_profile']} utilisateurs par profil")
    print(f"• {config['attempts_per_user']} tentatives par utilisateur")
    
    results = {}
    
    # 1. Simulateur classique
    print(f"\n📊 1/2 - Lancement du simulateur classique...")
    if update_classic_config(config_name):
        results['classic'] = run_classic_simulation()
    else:
        results['classic'] = False
    
    # 2. Simulateur avancé
    print(f"\n🔬 2/2 - Lancement du simulateur avancé...")
    results['advanced'] = run_advanced_simulation(config_name)
    
    # Résumé de la comparaison
    print(f"\n📋 RÉSUMÉ DE LA COMPARAISON:")
    print("=" * 50)
    print(f"• Simulateur classique: {'✅ Succès' if results['classic'] else '❌ Échec'}")
    print(f"• Simulateur avancé: {'✅ Succès' if results['advanced'] else '❌ Échec'}")
    
    if results['classic'] and results['advanced']:
        print(f"\n🎯 Les deux simulateurs ont terminé avec succès !")
        print(f"   📁 Résultats classiques: tests/simulation_results/")
        print(f"   📁 Résultats avancés: tests/simulation_results_standard/")
        return True
    else:
        print(f"\n⚠️  Certains simulateurs ont échoué - Vérifiez les logs")
        return False

def main():
    """Fonction principale avec support multi-framework"""
    print("🎮 TESTS RAPIDES - SIMULATEUR ELO MULTI-FRAMEWORK")
    print("=" * 60)
    
    try:
        # Vérification des fichiers
        classic_path = Path(__file__).parent / "domain_elo_simulation.py"
        advanced_path = Path(__file__).parent / "advanced_elo_simulator.py"
        
        simulators_available = []
        if classic_path.exists():
            simulators_available.append("classic")
        if advanced_path.exists():
            simulators_available.append("advanced")
        
        if not simulators_available:
            print("❌ Aucun simulateur trouvé!")
            return 1
        
        print(f"📋 Simulateurs disponibles: {', '.join(simulators_available)}")
        
        # Choix du mode
        print(f"\n🎯 MODES DISPONIBLES:")
        print("  1. Simulateur classique")
        print("  2. Simulateur avancé") 
        print("  3. Mode comparaison (les deux)")
        
        mode_choice = input(f"\nChoisissez un mode (1-3): ").strip()
        
        if mode_choice == "3":
            # Mode comparaison
            if len(simulators_available) < 2:
                print("❌ Mode comparaison nécessite les deux simulateurs")
                return 1
            return 0 if run_comparison_mode() else 1
        
        # Mode simulateur unique
        if mode_choice == "1":
            simulator_type = "classic"
        elif mode_choice == "2":
            simulator_type = "advanced"
        else:
            print("❌ Choix de mode invalide")
            return 1
        
        if simulator_type not in simulators_available:
            print(f"❌ Simulateur {simulator_type} non disponible")
            return 1
        
        simulator = SIMULATORS[simulator_type]
        print(f"\n📋 Simulateur sélectionné: {simulator['name']}")
        print(f"    {simulator['description']}")
        
        # Choix de la configuration
        print(f"\n⚙️  CONFIGURATIONS DISPONIBLES:")
        print("=" * 50)
        for name, config in QUICK_CONFIGS.items():
            print(f"  {name}: {config['description']}")
        
        print(f"\nChoisissez une configuration:")
        for i, (name, config) in enumerate(QUICK_CONFIGS.items(), 1):
            print(f"  {i}. {name} - {config['description']}")
        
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
        
        # Lancement selon le type de simulateur
        if simulator_type == "classic":
            if update_classic_config(config_name):
                if run_classic_simulation():
                    print(f"\n📊 Résultats disponibles dans: tests/simulation_results/")
                    return 0
                else:
                    return 1
            else:
                return 1
        
        elif simulator_type == "advanced":
            config = QUICK_CONFIGS[config_name]
            print(f"✅ Configuration avancée '{config_name}' sélectionnée:")
            print(f"   • Preset: {config['advanced_preset']}")
            print(f"   • {config['description']}")
            
            if run_advanced_simulation(config_name):
                print(f"\n📊 Résultats disponibles dans: tests/simulation_results_{config['advanced_preset']}/")
                return 0
            else:
                return 1
        
        else:
            print(f"❌ Type de simulateur inconnu: {simulator_type}")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompu par l'utilisateur")
        return 1
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)