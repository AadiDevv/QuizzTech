from abc import ABC, abstractmethod
from typing import List, Optional
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO
from domain.entities.user import UserStats
from application.dtos.userStats_dtos import UserStatsResponseDTO
<<<<<<< HEAD
from infrastructure.models.tortoise_models import UserStats
=======
from application.dtos.common import DeleteResult

>>>>>>> CRUD

class IUserStatsRepository(ABC):
    #   Read
    @abstractmethod
    async def get_user_stats(self, user_id: int, **filter) -> Optional[UserStats]:
        """Récupère les stats d'un utilisateur pour une catégorie et difficulté spécifiques"""
        pass

    @abstractmethod
    async def get_all_user_stats(self, user_id: int) -> List[UserStats]:
        """Récupère toutes les stats d'un utilisateur"""
        pass

    #   Create
    @abstractmethod
    async def get_stats_for_all_users(self) -> List[UserStatsResponseDTO]:
        """Récupère les stats de tous les utilisateurs"""
        pass
    
    @abstractmethod
    async def create_user_stats(self, stats: UserStats) -> UserStats:
        """Crée de nouvelles stats pour un utilisateur"""
        pass

    #   Update
    @abstractmethod
    async def update_user_stats(self, stats: UserStats) -> UserStats:
        """Met à jour les stats d'un utilisateur"""
        pass

    @abstractmethod
    async def upsert_user_stats(self, stats: UserStats) -> UserStats:
        """Créé ou met à jour les stats d'un utilisateur (upsert)"""
        pass

    #   Update or Create
    @abstractmethod
    async def bulk_upsert_user_stats(self, user_id: int, stats_to_update: List[UserStats], stats_to_create: List[UserStats], existing_stats: List[UserStats]) -> List[UserStats]:
        """Upsert en batch pour plusieurs stats"""
        pass

    #   Delete
    @abstractmethod
    async def delete_user_stats(self, user_id: int, **filter) -> DeleteResult:
        """Supprime les stats d'un utilisateur"""
        pass
