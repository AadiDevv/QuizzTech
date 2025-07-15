# Interface
from application.interfaces.user_quiz_attempt_repository_interface import IUserQuizAttemptRepository
from application.interfaces.user_stats_repository_interface import IUserStatsRepository
from application.interfaces.user_repository_interface import UserRepositoryInterface
from application.interfaces.type_repository_interface import ITypeRepository
from application.interfaces.level_repository_interface import ILevelRepository

# Entity
from domain.entities.user import UserQuizAttempt

# DTO
from application.dtos.userQuizAttempt_dots import UserQuizAttemptCreateDTO, UserQuizAttemptResponseDTO

# UseCase
# ---
from datetime import datetime
from typing import TYPE_CHECKING, Optional, List
import asyncio

if TYPE_CHECKING:
    from application.usecases.userStats_usecase import UserStatsUseCase


class UserAttemptUseCase:
    def __init__(
        self,
        quiz_attempt_repo: IUserQuizAttemptRepository,
        user_stats_repo: IUserStatsRepository,
        user_repo: UserRepositoryInterface,
        type_repo: ITypeRepository,
        level_repo: ILevelRepository,
        user_stats_usecase: 'UserStatsUseCase',
    ):
        self.quiz_attempt_repo = quiz_attempt_repo
        self.user_stats_repo = user_stats_repo
        self.user_repo = user_repo
        self.type_repo = type_repo
        self.level_repo = level_repo
        self.user_stats_usecase = user_stats_usecase

    async def create_user_attempt(
        self, dto: UserQuizAttemptCreateDTO, total_questions_in_quiz: int = 15 
    ) -> UserQuizAttemptResponseDTO:
        """Créer une tentative de quiz et mettre à jour les statistiques 1. Valider les données
        2. Créer l'attempt
        3. Retrouver ou créer les UserStats
        4. Mettre à jour les stats avec les résultats
        5. Recalculer le niveau
        6. Sauvegarder les stats
        """

        # 1. via [interface - repository] Validation et récupération des entités
        user, category, difficulty = await asyncio.gather(
            self.user_repo.find_by_id(str(dto.user_id)),
            self.type_repo.cat_find_by_id(dto.category_id),
            self.type_repo.diff_find_by_id(dto.difficulty_id)
        )
        
        if not user:
            raise ValueError(f"Utilisateur {dto.user_id} introuvable")
        if not category:
            raise ValueError(f"Catégorie {dto.category_id} introuvable")
        if not difficulty:
            raise ValueError(f"Difficulté {dto.difficulty_id} introuvable")

        # 2. via [entity] Créer l'entité UserQuizAttempt
        quiz_attempt = UserQuizAttempt(
            id=0,
            user=user,
            category=category,
            difficulty=difficulty,
            correct_answers=dto.correct_answers,
            time_taken_seconds=dto.time_taken_seconds,
            xp_earned=dto.xp_earned * difficulty.xp_factor,
            attempted_at=dto.attempted_at or datetime.now(),
        )

        # Traitement parallèle : création attempt + mise à jour stats
        saved_attempt, _ = await asyncio.gather(
            # [interface - repository]
            self.quiz_attempt_repo.create_user_quiz_attempt(quiz_attempt),
            # [usecase - userStats]
            self.user_stats_usecase.update_all_user_stats(quiz_attempt, total_questions_in_quiz)
        )

        # Validation des IDs pour la réponse
        if (
            saved_attempt.user.id is None
            or saved_attempt.category.id is None
            or saved_attempt.difficulty.id is None
        ):
            raise ValueError(
                "Les IDs user, category et difficulty sont requis pour la réponse"
            )

        return UserQuizAttemptResponseDTO(
            id=saved_attempt.id,
            user_id=saved_attempt.user.id,
            category_id=saved_attempt.category.id,
            difficulty_id=saved_attempt.difficulty.id,
            correct_answers=saved_attempt.correct_answers,
            time_taken_seconds=saved_attempt.time_taken_seconds,
            xp_earned=saved_attempt.xp_earned,
            attempted_at=saved_attempt.attempted_at,
        )

    async def get_user_attempts(
        self, user_id: int, category_id: Optional[int] = None, difficulty_id: Optional[int] = None
    ) -> List[UserQuizAttemptResponseDTO]:
        """Récupère les tentatives d'un utilisateur avec filtres optionnels par catégorie et difficulté"""
        filters = {"user_id": user_id}
        if category_id:
            filters["category_id"] = category_id
        if difficulty_id:
            filters["difficulty_id"] = difficulty_id
            
        attempts = await self.quiz_attempt_repo.find(**filters)

        return [
            UserQuizAttemptResponseDTO(
                id=attempt.id,
                user_id=attempt.user.id,
                category_id=attempt.category.id,
                difficulty_id=attempt.difficulty.id,
                correct_answers=attempt.correct_answers,
                time_taken_seconds=attempt.time_taken_seconds,
                xp_earned=attempt.xp_earned,
                attempted_at=attempt.attempted_at,
            )
            for attempt in attempts
        ]
