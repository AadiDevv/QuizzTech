# Interface
from domain.interfaces.user_quiz_attempt_repository_interface import (
    IUserQuizAttemptRepository,
)

# Model
from infrastructure.models.tortoise_models import (
    UserQuizAttempt as UserQuizAttemptModel,
    User as UserModel,
    Category as CategoryModel,
    Difficulty as DifficultyModel,
)

# Entity
from domain.entities.user import UserQuizAttempt, User
from domain.entities.types import Category, Difficulty

# ---
from typing import List, Optional
from tortoise.exceptions import IntegrityError
from application.dtos.common import DeleteResult


class UserQuizAttemptRepository(IUserQuizAttemptRepository):
    """Repository pour la gestion des tentatives de quiz"""

    async def create_user_quiz_attempt(
        self, quiz_attempt: UserQuizAttempt
    ) -> UserQuizAttempt:
        """Crée une nouvelle tentative de quiz"""
        try:
            # Validation des IDs requis
            if (
                not quiz_attempt.user.id
                or not quiz_attempt.category.id
                or not quiz_attempt.difficulty.id
            ):
                raise ValueError("Les IDs user, category et difficulty sont requis")

            attempt_model = await UserQuizAttemptModel.create(
                user_id=quiz_attempt.user.id,
                category_id=quiz_attempt.category.id,
                difficulty_id=quiz_attempt.difficulty.id,
                correct_answers=quiz_attempt.correct_answers,
                time_taken_seconds=quiz_attempt.time_taken_seconds,
                xp_earned=quiz_attempt.xp_earned,
                attempted_at=quiz_attempt.attempted_at,
            )

            # Recharger avec les relations
            attempt_model = await UserQuizAttemptModel.get(
                id=attempt_model.id
            ).prefetch_related("user", "category", "difficulty")

            return await self._convert_to_entity(attempt_model)

        except IntegrityError as e:
            raise ValueError(f"Erreur lors de la création de la tentative : {str(e)}")

    async def find(self, **filters) -> List[UserQuizAttempt]:
        """Trouve les tentatives selon les filtres"""
        query = UserQuizAttemptModel.all().prefetch_related(
            "user", "category", "difficulty"
        )

        # Appliquer les filtres
        if "user_id" in filters:
            query = query.filter(user_id=filters["user_id"])
        if "category_id" in filters:
            query = query.filter(category_id=filters["category_id"])
        if "difficulty_id" in filters:
            query = query.filter(difficulty_id=filters["difficulty_id"])

        # Ordonner par date (plus récent d'abord)
        query = query.order_by("-attempted_at")

        attempt_models = await query

        return [await self._convert_to_entity(model) for model in attempt_models]

    async def _convert_to_entity(self, model: UserQuizAttemptModel) -> UserQuizAttempt:
        """Convertit un modèle Tortoise en entité du domaine"""
        # Convertir User
        user_entity = User(
            id=model.user.id,
            username=model.user.username,
            email=model.user.email,
            is_active=model.user.is_active,
            created_at=model.user.created_at,
            updated_at=model.user.updated_at,
        )

        # Convertir Category
        category_entity = Category(
            id=model.category.id,
            name=model.category.name,
            source=model.category.source,
            external_id=model.category.external_id,
            isTag=model.category.isTag,
        )

        # Convertir Difficulty
        difficulty_entity = Difficulty(
            id=model.difficulty.id,
            name=model.difficulty.name,
            xp_factor=model.difficulty.xp_factor,
        )

        # Créer l'entité UserQuizAttempt
        return UserQuizAttempt(
            id=model.id,
            user=user_entity,
            category=category_entity,
            difficulty=difficulty_entity,
            correct_answers=model.correct_answers,
            time_taken_seconds=model.time_taken_seconds,
            xp_earned=model.xp_earned,
            attempted_at=model.attempted_at,
        )

    async def update_user_quiz_attempt(
        self, user_quiz_attempt: UserQuizAttempt
    ) -> UserQuizAttempt:
        """Met à jour un essai de quiz"""
        # Vérifier que l'ID existe
        if not user_quiz_attempt.id:
            raise ValueError("L'ID de la tentative est requis pour la mise à jour")

        # Mettre à jour le modèle
        await UserQuizAttemptModel.filter(id=user_quiz_attempt.id).update(
            correct_answers=user_quiz_attempt.correct_answers,
            time_taken_seconds=user_quiz_attempt.time_taken_seconds,
            xp_earned=user_quiz_attempt.xp_earned,
            attempted_at=user_quiz_attempt.attempted_at,
        )

        # Recharger le modèle avec les relations pour le retour
        updated_model = await UserQuizAttemptModel.get(
            id=user_quiz_attempt.id
        ).prefetch_related("user", "category", "difficulty")

        return await self._convert_to_entity(updated_model)

    async def delete_user_quiz_attempts(self, attempt_ids: List[int]) -> DeleteResult:
        """Supprime une liste d'essais de quiz par leurs IDs"""
        # Supprimer les tentatives
        deleted_count = await UserQuizAttemptModel.filter(id__in=attempt_ids).delete()

        return DeleteResult(
            success=deleted_count > 0,
            message=(
                f"Suppression de {deleted_count} tentative(s) réussie"
                if deleted_count > 0
                else "Aucune tentative trouvée à supprimer"
            ),
            deleted_count=deleted_count,
        )
