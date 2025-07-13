# Interface
from application.interfaces.user_stats_repository_interface import IUserStatsRepository
from application.interfaces.level_repository_interface import ILevelRepository

# Entity
from domain.entities.user import UserQuizAttempt, User, UserStats

# DTO

# ---
from typing import Optional


class UserStatsUseCase:
    def __init__(
        self,
        user_stats_repo: IUserStatsRepository,
        level_repo: ILevelRepository,
    ):
        self.user_stats_repo = user_stats_repo
        self.level_repo = level_repo

    # async def find_user_stats(self, **filter) -> 
    async def _update_all_user_stats(self, attempt: UserQuizAttempt, total_questions_in_quiz: int):
        """Met à jour toutes les stats agrégées"""
        stats_configs = [
            (attempt.category.id, attempt.difficulty.id),  # spécifique
            (attempt.category.id, None),                   # par catégorie  
            (None, attempt.difficulty.id),                 # par difficulté
            (None, None),                                  # global
        ]
        # 1. via [usecase] Mettre à jour les stats spécifiques
        for category_id, difficulty_id in stats_configs:
            await self._update_single_stat(
                attempt, total_questions_in_quiz, category_id, difficulty_id
            )

    async def _update_single_stat(self, attempt: UserQuizAttempt, total_questions_in_quiz: int, 
                                category_id: Optional[int], difficulty_id: Optional[int]):
        """Met à jour une stat spécifique"""
        if attempt.user.id is None:
            raise ValueError("L'ID utilisateur est requis pour mettre à jour les stats")
            
        filters = {"category_id": category_id, "difficulty_id": difficulty_id}
        existing_stats = await self.user_stats_repo.get_user_stats(attempt.user.id, **filters)
        
        if existing_stats:
            # [entity - UserStats] Mettre à jour les stats spécifiques
            updated_stats = existing_stats.add_quiz_attempt(attempt, total_questions_in_quiz)
        else:
            # [interface - level_repo]
            default_level = await self.level_repo.get_default_level()
            # [entity - UserStats] 
            updated_stats = UserStats.create_new_stats(
                user=attempt.user,
                category=attempt.category if category_id is not None else None,
                difficulty=attempt.difficulty if difficulty_id is not None else None,
                level=default_level,
                attempt=attempt,
                total_questions_in_quiz=total_questions_in_quiz,
            )
          # Recalculer niveau et sauvegarder
        new_level = await self.level_repo.get_level_by_xp(updated_stats.total_xp)
        if new_level:
            updated_stats.level = new_level
        
        await self.user_stats_repo.upsert_user_stats(updated_stats)