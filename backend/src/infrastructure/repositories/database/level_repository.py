# Interface
from application.interfaces.level_repository_interface import ILevelRepository
# Model
from infrastructure.models.tortoise_models import Level as LevelModel
# Entity
from domain.entities.types import Level
# ---
from typing import List, Optional

class LevelRepository(ILevelRepository):
    
    async def get_all_levels(self) -> List[Level]:
        """Récupère tous les niveaux"""
        level_models = await LevelModel.all().order_by('min_xp')
        
        return [
            Level(
                id=level_model.id,
                name=level_model.name,
                min_xp=level_model.min_xp,
                max_xp=level_model.max_xp
            )
            for level_model in level_models
        ]
    
    async def get_level_by_id(self, level_id: int) -> Optional[Level]:
        """Récupère un niveau par son ID"""
        level_model = await LevelModel.get_or_none(id=level_id)
        
        if not level_model:
            return None
        
        return Level(
            id=level_model.id,
            name=level_model.name,
            min_xp=level_model.min_xp,
            max_xp=level_model.max_xp
        )
    
    async def get_level_by_xp(self, xp: float) -> Optional[Level]:
        """Récupère le niveau correspondant à une quantité d'XP"""
        # Trouver le niveau approprié selon l'XP
        level_model = await LevelModel.filter(
            min_xp__lte=xp,
            max_xp__gte=xp
        ).first()
        
        if not level_model:
            # Si aucun niveau exacte, prendre le plus élevé si l'XP dépasse le maximum
            level_model = await LevelModel.filter(min_xp__lte=xp).order_by('-max_xp').first()
        
        if not level_model:
            return None
        
        return Level(
            id=level_model.id,
            name=level_model.name,
            min_xp=level_model.min_xp,
            max_xp=level_model.max_xp
        )
    
    async def get_default_level(self) -> Level:
        """Récupère le niveau par défaut (niveau 1)"""
        level_model = await LevelModel.filter().order_by('min_xp').first()
        
        if not level_model:
            raise ValueError("Aucun niveau par défaut trouvé dans la base de données")
        
        return Level(
            id=level_model.id,
            name=level_model.name,
            min_xp=level_model.min_xp,
            max_xp=level_model.max_xp
        )
