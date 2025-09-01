# region IMPORTS
import asyncio
import aiohttp
import logging
from typing import List, Dict, Any
from datetime import datetime
import os
import sys
from pathlib import Path

# Ajout du chemin src au PYTHONPATH
current_dir = Path(__file__).parent.parent.parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from domain.value_objects.quiz_constants import QUIZ_CATEGORIES, QUIZ_TAGS
# endregion

# region CONFIGURATION
logger = logging.getLogger(__name__)

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
SYNC_INTERVAL_HOURS = 12  # Intervalle de synchronisation en heures
# endregion

# region SERVICE DE SYNCHRONISATION
class ConstantsSyncService:
    """Service de synchronisation des constantes avec la base de données"""
    
    def __init__(self):
        self.api_url = f"{API_BASE_URL}/types/categories"
        self.last_sync = None
        
    async def fetch_categories(self) -> List[Dict[str, Any]]:
        """Récupère les catégories depuis l'API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.api_url) as response:
                    if response.status == 200:
                        categories = await response.json()
                        logger.info(f"✅ Récupération de {len(categories)} catégories depuis l'API")
                        return categories
                    else:
                        logger.error(f"❌ Erreur API: {response.status}")
                        return []
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération des catégories: {e}")
            return []
    
    def update_constants(self, categories: List[Dict[str, Any]]) -> None:
        """Met à jour les constantes QUIZ_CATEGORIES et QUIZ_TAGS"""
        try:
            # Séparer les catégories et les tags
            quiz_categories = []
            quiz_tags = []
            
            for category in categories:
                name = category.get('name', '').strip()
                is_tag = category.get('isTag', False)
                
                if name:
                    if is_tag:
                        quiz_tags.append(name)
                    else:
                        quiz_categories.append(name)
            
            # Mettre à jour les constantes dans le fichier
            self._write_constants_file(quiz_categories, quiz_tags)
            
            logger.info(f"✅ Constantes mises à jour: {len(quiz_categories)} catégories, {len(quiz_tags)} tags")
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour des constantes: {e}")
    
    def _write_constants_file(self, categories: List[str], tags: List[str]) -> None:
        """Écrit les nouvelles constantes dans le fichier"""
        constants_file = Path(__file__).parent.parent.parent / "domain" / "value_objects" / "quiz_constants.py"
        
        # Générer le contenu du fichier
        content = f'''# region CONSTANTES SYNCHRONISÉES
# Dernière synchronisation: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
# Source: {self.api_url}

QUIZ_CATEGORIES = {categories}

QUIZ_TAGS = {tags}
# endregion
'''
        
        # Écrire le fichier
        constants_file.write_text(content, encoding='utf-8')
        logger.info(f"📝 Fichier {constants_file} mis à jour")
    
    async def sync_constants(self) -> None:
        """Synchronise les constantes avec la base de données"""
        logger.info("🔄 Début de la synchronisation des constantes...")
        
        categories = await self.fetch_categories()
        if categories:
            self.update_constants(categories)
            self.last_sync = datetime.now()
        else:
            logger.warning("⚠️ Aucune catégorie récupérée, synchronisation annulée")
    
    async def start_periodic_sync(self) -> None:
        """Démarre la synchronisation périodique"""
        logger.info(f"🚀 Démarrage de la synchronisation périodique (toutes les {SYNC_INTERVAL_HOURS}h)")
        
        # Synchronisation initiale
        await self.sync_constants()
        
        # Boucle de synchronisation périodique
        while True:
            try:
                # Attendre l'intervalle configuré
                await asyncio.sleep(SYNC_INTERVAL_HOURS * 3600)  # Conversion en secondes
                
                # Synchronisation périodique
                await self.sync_constants()
                
            except Exception as e:
                logger.error(f"❌ Erreur dans la synchronisation périodique: {e}")
                # Attendre 1 heure avant de réessayer en cas d'erreur
                await asyncio.sleep(3600)
# endregion

# region INSTANCE GLOBALE
# Instance globale du service pour être utilisée dans main.py
constants_sync_service = ConstantsSyncService()
# endregion
