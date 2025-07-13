# Interface
from application.interfaces.user_stats_repository_interface import IUserStatsRepository
from application.interfaces.level_repository_interface import ILevelRepository

# Entity
from domain.entities.user import UserQuizAttempt, User, UserStats

# DTO
from application.dtos.userStats_dtos import UserStatsResponseDTO
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO
# ---
from typing import Optional, List


class UserStatsUseCase:
    def __init__(
        self,
        user_stats_repo: IUserStatsRepository,
        level_repo: ILevelRepository,
    ):
        self.user_stats_repo = user_stats_repo
        self.level_repo = level_repo

    # ============== Lié a une requete utilisateur (dashboard) ========================
    async def get_user_stats(self, user_id: int, **filter) -> Optional[UserStatsResponseDTO]:
        stats = await self.user_stats_repo.get_user_stats(user_id, **filter)
        
        if stats:
            return self._convert_to_dto_response(stats)
        return None
    
    async def get_all_user_stats(self, user_id: int) -> List[UserStatsResponseDTO]:
        stats = await self.user_stats_repo.get_all_user_stats(user_id)
        return [self._convert_to_dto_response(stat) for stat in stats]

    # ==============Lié aux user attempts, mais pas lié a une requête direct utilisateur ========================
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
    
    # ============== Methodes utilitaires ========================
    def _convert_to_dto_response(self, stats: UserStats) -> UserStatsResponseDTO:
        return UserStatsResponseDTO(
            user_id=stats.user.id,
            category=CategoryResponseDTO(
                id=stats.category.id,
                name=stats.category.name,
                source=stats.category.source,
                external_id=stats.category.external_id,
                user_attemps_nb=stats.category.user_attemps_nb
            ) if stats.category else None,
            difficulty=DifficultyResponseDTO(
                id=stats.difficulty.id,
                name=stats.difficulty.name,
                xp_factor=stats.difficulty.xp_factor,
                user_attemps_nb=stats.difficulty.user_attemps_nb
            ) if stats.difficulty else None,
            total_quizzes=stats.total_quizzes,
            total_questions=stats.total_questions,
            total_correct_answers=stats.total_correct_answers,
            total_xp=stats.total_xp,
            level_name=stats.level.name,
            ratio_correct_answers=stats.ratio_correct_answers(),
            performance_rating=stats.performance_rating(),
            average_time_per_question=stats.average_time_per_question(),
            average_time_per_quiz=stats.average_time_per_quiz()
        )