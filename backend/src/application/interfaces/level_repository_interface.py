from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.types import Level
from application.dtos.common import DeleteResult

class ILevelRepository(ABC):

     #   Create
    # @abstractmethod
    async def create_level(self, level: Level) -> Level:
        """Crée un niveau"""
        pass
    
    #   Read
    @abstractmethod
    async def get_all_levels(self) -> List[Level]:
        """Récupère tous les niveaux"""
        pass

    @abstractmethod
    async def get_level_by_id(self, level_id: int) -> Optional[Level]:
        """Récupère un niveau par son ID"""
        pass

    @abstractmethod
    async def get_level_by_xp(self, xp: float) -> Optional[Level]:
        """Récupère le niveau correspondant à une quantité d'XP"""
        pass

    @abstractmethod
    async def get_default_level(self) -> Level:
        """Récupère le niveau par défaut (niveau 1)"""
        pass

    #   Update
    @abstractmethod
    async def update_level(self, level: Level) -> Level:
        """Met à jour un niveau"""
        pass
    
    #   Delete
    @abstractmethod 
    async def delete_levels(self, level_ids: List[int]) -> DeleteResult:
        """supprime une liste de niveaux par leurs IDs"""
        pass
