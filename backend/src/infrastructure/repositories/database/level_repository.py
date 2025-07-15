# Interface
from application.interfaces.level_repository_interface import ILevelRepository

# Model
from infrastructure.models.tortoise_models import Level as LevelModel

# Entity
from domain.entities.types import Level

from typing import List, Optional
import asyncio


class LevelRepository(ILevelRepository):
    
    def __init__(self):
        self._levels_cache = None
        self._cache_lock = asyncio.Lock()

    async def get_all_levels(self) -> List[Level]:
        """Récupère tous les niveaux avec cache en mémoire"""
        async with self._cache_lock:
            if self._levels_cache is None:
                level_models = await LevelModel.all().order_by("min_xp")
                self._levels_cache = [
                    Level(
                        id=level_model.id,
                        name=level_model.name,
                        min_xp=level_model.min_xp,
                        max_xp=level_model.max_xp,
                    )
                    for level_model in level_models
                ]
        return self._levels_cache.copy()

    async def get_level_by_id(self, level_id: int) -> Optional[Level]:
        """Récupère un niveau par son ID en utilisant le cache"""
        levels = await self.get_all_levels()
        return next((level for level in levels if level.id == level_id), None)

    async def get_level_by_xp(self, xp: float) -> Optional[Level]:
        """Récupère le niveau correspondant à une quantité d'XP en utilisant le cache"""
        levels = await self.get_all_levels()
        
        # Trouver le niveau approprié selon l'XP
        for level in levels:
            if level.min_xp <= xp <= level.max_xp:
                return level
        
        # Si aucun niveau exact, prendre le plus élevé si l'XP dépasse le maximum
        max_level = None
        for level in levels:
            if level.min_xp <= xp:
                if max_level is None or level.max_xp > max_level.max_xp:
                    max_level = level
        
        return max_level

    async def get_default_level(self) -> Level:
        """Récupère le niveau par défaut (premier niveau) en utilisant le cache"""
        levels = await self.get_all_levels()
        
        if not levels:
            raise ValueError("Aucun niveau par défaut trouvé dans la base de données")
        
        return levels[0]

    def clear_cache(self):
        """Nettoie le cache (utile pour les tests ou si les niveaux changent)"""
        self._levels_cache = None
