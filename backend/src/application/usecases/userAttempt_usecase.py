# Interface
from application.interfaces.user_quiz_attempt_repository_interface import IUserQuizAttemptRepository
from application.interfaces.user_stats_repository_interface import IUserStatsRepository
from application.interfaces.user_repository_interface import UserRepositoryInterface
from application.interfaces.type_repository_interface import ITypeRepository
from application.interfaces.level_repository_interface import ILevelRepository
# Entity
from domain.entities.user import UserQuizAttempt, User, UserStats
from domain.entities.types import Category, Difficulty, Level
# DTO
from application.dtos.userQuizAttempt_dots import UserQuizAttemptCreateDTO, UserQuizAttemptResponseDTO
# ---
from typing import Optional
from datetime import datetime

class UserAttemptUseCase:
    def __init__(
        self, 
        quiz_attempt_repo: IUserQuizAttemptRepository,
        user_stats_repo: IUserStatsRepository,
        user_repo: UserRepositoryInterface,
        type_repo: ITypeRepository,
        level_repo: ILevelRepository
    ):
        self.quiz_attempt_repo = quiz_attempt_repo
        self.user_stats_repo = user_stats_repo
        self.user_repo = user_repo
        self.type_repo = type_repo
        self.level_repo = level_repo
        
    async def create_user_attempt(self, dto: UserQuizAttemptCreateDTO, total_questions_in_quiz: int = 15) -> UserQuizAttemptResponseDTO:
        """
        Logique métier principale : Créer un attempt et mettre à jour les stats
        
        1. Valider les données
        2. Créer l'attempt
        3. Retrouver ou créer les UserStats
        4. Mettre à jour les stats avec les résultats
        5. Recalculer le niveau
        6. Sauvegarder les stats
        """
        
        # 1. Validation et récupération des entités
        user = await self.user_repo.find_by_id(str(dto.user_id))
        if not user:
            raise ValueError(f"Utilisateur {dto.user_id} introuvable")
            
        category = await self.type_repo.cat_find_by_id(dto.category_id)
        if not category:
            raise ValueError(f"Catégorie {dto.category_id} introuvable")
            
        difficulty = await self.type_repo.diff_find_by_id(dto.difficulty_id)
        if not difficulty:
            raise ValueError(f"Difficulté {dto.difficulty_id} introuvable")
        
        # 2. Créer l'entité UserQuizAttempt
        quiz_attempt = UserQuizAttempt(
            id=0,  # Sera généré par la DB
            user=user,
            category=category,
            difficulty=difficulty,
            correct_answers=dto.correct_answers,
            time_taken_seconds=dto.time_taken_seconds,
            xp_earned=dto.xp_earned,
            attempted_at=dto.attempted_at or datetime.now()
        )
        
        # 3. Sauvegarder l'attempt
        saved_attempt = await self.quiz_attempt_repo.create_user_quiz_attempt(quiz_attempt)
        
        # 4. Logique métier : Mettre à jour les UserStats
        await self._update_user_stats(saved_attempt, total_questions_in_quiz)
        
        # 5. Retourner la réponse
        # Validation des IDs pour la réponse
        if saved_attempt.user.id is None or saved_attempt.category.id is None or saved_attempt.difficulty.id is None:
            raise ValueError("Les IDs user, category et difficulty sont requis pour la réponse")
        
        return UserQuizAttemptResponseDTO(
            id=saved_attempt.id,
            user_id=saved_attempt.user.id,
            category_id=saved_attempt.category.id,
            difficulty_id=saved_attempt.difficulty.id,
            correct_answers=saved_attempt.correct_answers,
            time_taken_seconds=saved_attempt.time_taken_seconds,
            xp_earned=saved_attempt.xp_earned,
            attempted_at=saved_attempt.attempted_at
        )
    
    async def _update_user_stats(self, attempt: UserQuizAttempt, total_questions_in_quiz: int):
        """
        Logique métier : Mettre à jour les UserStats avec les résultats de l'attempt
        """
        # Validation des IDs
        if attempt.user.id is None or attempt.category.id is None or attempt.difficulty.id is None:
            raise ValueError("Les IDs user, category et difficulty sont requis")
        
        # Récupérer les stats existantes
        existing_stats = await self.user_stats_repo.get_user_stats_by_category_difficulty(
            attempt.user.id, 
            attempt.category.id, 
            attempt.difficulty.id
        )
        
        if existing_stats:
            # Stats existantes : utiliser la logique métier de l'entité pour les mettre à jour
            updated_stats = existing_stats.add_quiz_attempt(attempt, total_questions_in_quiz)
            
            # Recalculer le niveau selon l'XP
            new_level = await self.level_repo.get_level_by_xp(updated_stats.total_xp)
            if new_level:
                updated_stats.level = new_level
            
            # Sauvegarder les stats mises à jour
            await self.user_stats_repo.update_user_stats(updated_stats)
            
        else:
            # Premières stats pour cette combinaison user/category/difficulty
            default_level = await self.level_repo.get_default_level()
            
            # Utiliser la logique métier de l'entité pour créer les stats
            new_stats = UserStats.create_new_stats(
                user=attempt.user,
                category=attempt.category,
                difficulty=attempt.difficulty,
                level=default_level,
                attempt=attempt,
                total_questions_in_quiz=total_questions_in_quiz
            )
            
            # Recalculer le niveau selon l'XP
            appropriate_level = await self.level_repo.get_level_by_xp(new_stats.total_xp)
            if appropriate_level:
                new_stats.level = appropriate_level
            
            # Sauvegarder les nouvelles stats
            await self.user_stats_repo.create_user_stats(new_stats)
    
    async def get_user_attempts(self, user_id: int, category_id: Optional[int] = None, difficulty_id: Optional[int] = None) -> list[UserQuizAttemptResponseDTO]:
        """
        Récupère les attempts d'un utilisateur avec filtres optionnels
        """
        filters = {"user_id": user_id}
        if category_id:
            filters["category_id"] = category_id
        if difficulty_id:
            filters["difficulty_id"] = difficulty_id
            
        attempts = await self.quiz_attempt_repo.find(**filters)
        
        result = []
        for attempt in attempts:
            # Validation des IDs pour chaque attempt
            if attempt.user.id is None or attempt.category.id is None or attempt.difficulty.id is None:
                continue  # Ignorer les attempts avec des IDs manquants
            
            result.append(UserQuizAttemptResponseDTO(
                id=attempt.id,
                user_id=attempt.user.id,
                category_id=attempt.category.id,
                difficulty_id=attempt.difficulty.id,
                correct_answers=attempt.correct_answers,
                time_taken_seconds=attempt.time_taken_seconds,
                xp_earned=attempt.xp_earned,
                attempted_at=attempt.attempted_at
            ))
        
        return result
        