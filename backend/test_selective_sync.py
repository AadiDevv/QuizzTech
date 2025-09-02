#!/usr/bin/env python3
"""
Test du service de synchronisation sélective des constantes
"""

import asyncio
import sys
from pathlib import Path

# Ajout du chemin src au PYTHONPATH
current_dir = Path(__file__).parent / "src"
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from infrastructure.services.constants_sync_service import ConstantsSyncService

def test_selective_update():
    """Test de la mise à jour sélective"""
    print("🧪 TEST DE LA SYNCHRONISATION SÉLECTIVE")
    print("=" * 50)
    
    # Créer une instance du service
    service = ConstantsSyncService()
    
    # Données de test - simulation d'une réponse API
    mock_categories = [
        {"name": "SQL", "isTag": False},
        {"name": "CMS", "isTag": False}, 
        {"name": "DevOps", "isTag": False},
        {"name": "Linux", "isTag": True},
        {"name": "Docker", "isTag": True},
        {"name": "Python", "isTag": True},
        {"name": "NouvelleCat", "isTag": False},  # Nouvelle catégorie
        {"name": "NouveauTag", "isTag": True},   # Nouveau tag
    ]
    
    print("📋 Données de test:")
    print(f"  - Categories: {[c['name'] for c in mock_categories if not c['isTag']]}")
    print(f"  - Tags: {[c['name'] for c in mock_categories if c['isTag']]}")
    print()
    
    # Lire les constantes actuelles
    current_categories, current_tags = service._read_current_constants()
    print("📊 Constantes actuelles:")
    print(f"  - Categories actuelles: {current_categories}")
    print(f"  - Tags actuels: {current_tags}")
    print()
    
    # Tester la mise à jour
    print("🔄 Test de la mise à jour sélective...")
    service.update_constants(mock_categories)
    
    # Lire les nouvelles constantes
    new_categories, new_tags = service._read_current_constants()
    print("\n📊 Constantes après synchronisation:")
    print(f"  - Categories: {new_categories}")
    print(f"  - Tags: {new_tags}")
    
    # Vérifications
    print("\n✅ Vérifications:")
    
    # Vérifier que les nouvelles données sont présentes
    expected_categories = ["SQL", "CMS", "DevOps", "NouvelleCat"]
    expected_tags = ["Linux", "Docker", "Python", "NouveauTag"]
    
    categories_ok = set(expected_categories).issubset(set(new_categories))
    tags_ok = set(expected_tags).issubset(set(new_tags))
    
    print(f"  - Nouvelles catégories présentes: {'✅' if categories_ok else '❌'}")
    print(f"  - Nouveaux tags présents: {'✅' if tags_ok else '❌'}")
    
    if categories_ok and tags_ok:
        print("\n🎉 Test réussi ! La synchronisation sélective fonctionne.")
    else:
        print("\n❌ Test échoué ! Problème avec la synchronisation.")

if __name__ == "__main__":
    test_selective_update()

