from abc import ABC, abstractmethod
from typing import List, Optional
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO
from domain.entities.user import UserStats
from application.dtos.userStats_dtos import UserStatsResponseDTO
from infrastructure.models.tortoise_models import UserStats

class IUserStatsRepository(ABC):
    @abstractmethod
    async def get_user_stats(self, user_id: int, **filter) -> Optional[UserStats]:
        """Récupère les stats d'un utilisateur pour une catégorie et difficulté spécifiques"""
        pass

    @abstractmethod
    async def get_all_user_stats(self, user_id: int) -> List[UserStats]:
        """Récupère toutes les stats d'un utilisateur"""
        pass

    async def get_all_users_stats(self) -> list[UserStatsResponseDTO]:
        stats = await UserStats.all().prefetch_related("category", "difficulty", "level", "user").order_by("-total_xp") 

        results = []
        for stat in stats:
            category_dto = CategoryResponseDTO.from_orm(stat.category) if stat.category else None
            difficulty_dto = DifficultyResponseDTO.from_orm(stat.difficulty) if stat.difficulty else None

            dto = UserStatsResponseDTO(
                user_id=stat.user_id,
                username=stat.user.username,
                category=category_dto,
                difficulty=difficulty_dto,
                total_quizzes=stat.total_quizzes,
                total_questions=stat.total_questions,
                total_correct_answers=stat.total_correct_answers,
                total_xp=stat.total_xp,
                level_name=stat.level.name if stat.level else "Inconnu",
                ratio_correct_answers=(
                    stat.total_correct_answers / stat.total_questions
                    if stat.total_questions > 0 else 0.0
                ),
                performance_rating=self._performance_rating(stat),
                average_time_per_question=(
                    stat.total_time_spent / stat.total_questions
                    if stat.total_questions > 0 else 0.0
                ),
                average_time_per_quiz=(
                    stat.total_time_spent / stat.total_quizzes
                    if stat.total_quizzes > 0 else 0.0
                )
            )
            results.append(dto)

        return results

    def _performance_rating(self, stat: UserStats) -> str:
        if stat.total_questions == 0:
            return "À améliorer"
        ratio = stat.total_correct_answers / stat.total_questions
        if ratio >= 0.9:
            return "Excellent"
        elif ratio >= 0.7:
            return "Bon"
        elif ratio >= 0.5:
            return "Moyen"
        else:
            return "À améliorer"
    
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

    @abstractmethod
    async def bulk_upsert_user_stats(self, user_id: int, stats_to_update: List[UserStats], stats_to_create: List[UserStats], existing_stats: List[UserStats]) -> List[UserStats]:
        """Upsert en batch pour plusieurs stats"""
        pass
