from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.user import UserStats

class IUserStatsRepository(ABC):
    @abstractmethod
    async def get_user_stats_by_category_difficulty(self, user_id: int, category_id: int, difficulty_id: int) -> Optional[UserStats]:
        """Récupère les stats d'un utilisateur pour une catégorie et difficulté spécifiques"""
        pass
    
    @abstractmethod
    async def get_all_user_stats(self, user_id: int) -> List[UserStats]:
        """Récupère toutes les stats d'un utilisateur"""
        pass
    
    @abstractmethod
    async def create_user_stats(self, stats: UserStats) -> UserStats:
        """Crée de nouvelles stats pour un utilisateur"""
        pass
    
    @abstractmethod
    async def update_user_stats(self, stats: UserStats) -> UserStats:
        """Met à jour les stats d'un utilisateur"""
        pass
    
    @abstractmethod
    async def upsert_user_stats(self, stats: UserStats) -> UserStats:
        """Créé ou met à jour les stats d'un utilisateur (upsert)"""
        pass
    
 