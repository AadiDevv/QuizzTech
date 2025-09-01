# region IMPORTS
import asyncio
import sys
import os
from pathlib import Path

# Ajout du chemin src au PYTHONPATH
current_dir = Path(__file__).parent
src_path = current_dir / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from infrastructure.services.constants_sync_service import constants_sync_service
# endregion

async def test_sync():
    """Test de la synchronisation des constantes"""
    print("🧪 Test de synchronisation des constantes...")
    
    try:
        # Test de récupération des catégories
        categories = await constants_sync_service.fetch_categories()
        print(f"✅ Récupération: {len(categories)} catégories")
        
        if categories:
            # Test de mise à jour des constantes
            constants_sync_service.update_constants(categories)
            print("✅ Mise à jour des constantes réussie")
            
            # Afficher les résultats
            from domain.value_objects.quiz_constants import QUIZ_CATEGORIES, QUIZ_TAGS
            print(f"📊 QUIZ_CATEGORIES: {len(QUIZ_CATEGORIES)} éléments")
            print(f"📊 QUIZ_TAGS: {len(QUIZ_TAGS)} éléments")
        else:
            print("⚠️ Aucune catégorie récupérée")
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")

if __name__ == "__main__":
    asyncio.run(test_sync())
