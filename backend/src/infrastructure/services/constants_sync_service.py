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
        """Met à jour les constantes QUIZ_CATEGORIES et QUIZ_TAGS de manière sélective"""
        try:
            # Séparer les catégories et les tags depuis l'API
            new_quiz_categories = []
            new_quiz_tags = []
            
            for category in categories:
                name = category.get('name', '').strip()
                is_tag = category.get('isTag', False)
                
                if name:
                    if is_tag:
                        new_quiz_tags.append(name)
                    else:
                        new_quiz_categories.append(name)
            
            # Lire les constantes actuelles
            current_categories, current_tags = self._read_current_constants()
            
            # Vérifier s'il y a des changements
            categories_changed = set(current_categories) != set(new_quiz_categories)
            tags_changed = set(current_tags) != set(new_quiz_tags)
            
            if categories_changed or tags_changed:
                # Fusionner intelligemment : garder celles qui n'ont pas changé
                final_categories = new_quiz_categories if categories_changed else current_categories
                final_tags = new_quiz_tags if tags_changed else current_tags
                
                # Mettre à jour le fichier avec les constantes fusionnées
                self._update_constants_file(final_categories, final_tags, categories_changed, tags_changed)
                
                logger.info(f"✅ Constantes mises à jour: {len(final_categories)} catégories{' (modifiées)' if categories_changed else ''}, {len(final_tags)} tags{' (modifiés)' if tags_changed else ''}")
            else:
                logger.info("ℹ️ Aucun changement détecté dans les constantes")
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour des constantes: {e}")
    
    def _read_current_constants(self) -> tuple[List[str], List[str]]:
        """Lit les constantes actuelles depuis le fichier"""
        try:
            constants_file = Path(__file__).parent.parent.parent / "domain" / "value_objects" / "quiz_constants.py"
            
            if not constants_file.exists():
                logger.warning("⚠️ Fichier de constantes introuvable, création d'un nouveau")
                return [], []
            
            # Importer les constantes actuelles
            current_categories = list(QUIZ_CATEGORIES) if QUIZ_CATEGORIES else []
            current_tags = list(QUIZ_TAGS) if QUIZ_TAGS else []
            
            return current_categories, current_tags
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de la lecture des constantes actuelles: {e}")
            return [], []
    
    def _update_constants_file(self, categories: List[str], tags: List[str], categories_changed: bool, tags_changed: bool) -> None:
        """Met à jour sélectivement les constantes dans le fichier"""
        constants_file = Path(__file__).parent.parent.parent / "domain" / "value_objects" / "quiz_constants.py"
        
        try:
            if constants_file.exists():
                # Lire le contenu existant
                content = constants_file.read_text(encoding='utf-8')
                
                # Remplacer seulement les constantes qui ont changé
                if categories_changed:
                    # Remplacer QUIZ_CATEGORIES
                    import re
                    categories_pattern = r'QUIZ_CATEGORIES\s*=\s*\[.*?\]'
                    new_categories_str = f"QUIZ_CATEGORIES = {categories}"
                    content = re.sub(categories_pattern, new_categories_str, content, flags=re.DOTALL)
                    logger.info("📝 QUIZ_CATEGORIES mis à jour")
                
                if tags_changed:
                    # Remplacer QUIZ_TAGS
                    import re
                    tags_pattern = r'QUIZ_TAGS\s*=\s*\[.*?\]'
                    new_tags_str = f"QUIZ_TAGS = {tags}"
                    content = re.sub(tags_pattern, new_tags_str, content, flags=re.DOTALL)
                    logger.info("📝 QUIZ_TAGS mis à jour")
                
                # Ajouter un commentaire de dernière synchronisation
                sync_comment = f"# Dernière synchronisation: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                if "# Dernière synchronisation:" in content:
                    content = re.sub(r'# Dernière synchronisation:.*', sync_comment, content)
                else:
                    # Ajouter le commentaire au début du fichier après les imports
                    lines = content.split('\n')
                    # Trouver la fin des imports/commentaires
                    insert_pos = 0
                    for i, line in enumerate(lines):
                        if line.strip().startswith('QUIZ_'):
                            insert_pos = i
                            break
                    lines.insert(insert_pos, sync_comment)
                    lines.insert(insert_pos + 1, "")
                    content = '\n'.join(lines)
                
                # Écrire le fichier mis à jour
                constants_file.write_text(content, encoding='utf-8')
                
            else:
                # Créer un nouveau fichier si il n'existe pas
                self._create_new_constants_file(categories, tags)
                
        except Exception as e:
            logger.error(f"❌ Erreur lors de la mise à jour du fichier: {e}")
            # Fallback: créer un nouveau fichier
            self._create_new_constants_file(categories, tags)
    
    def _create_new_constants_file(self, categories: List[str], tags: List[str]) -> None:
        """Crée un nouveau fichier de constantes"""
        constants_file = Path(__file__).parent.parent.parent / "domain" / "value_objects" / "quiz_constants.py"
        
        content = f'''# domain/value_objects/quiz_constants.py
# Règles métier : catégories et difficultés valides dans notre domaine
# Dernière synchronisation: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

QUIZ_CATEGORIES = {categories}

QUIZ_TAGS = {tags}

QUIZ_DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Format fixe - règle métier de notre domaine
QUIZ_FORMAT = {{
    "questions_per_quiz": 15,  # Format standard
    "api_max": 20,  # Limite de l'API externe
}}
'''
        
        constants_file.write_text(content, encoding='utf-8')
        logger.info(f"📝 Nouveau fichier de constantes créé: {constants_file}")
    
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
