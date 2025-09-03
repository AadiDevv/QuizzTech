# Interface
from domain.interfaces.user_stats_repository_interface import IUserStatsRepository
from domain.interfaces.level_repository_interface import ILevelRepository

# Model
from infrastructure.models.tortoise_models import UserStats as UserStatsModel
from infrastructure.models.tortoise_models import User as UserModel
from infrastructure.models.tortoise_models import Category as CategoryModel
from infrastructure.models.tortoise_models import Difficulty as DifficultyModel
from infrastructure.models.tortoise_models import Level as LevelModel

# Entity
from domain.entities.user import UserStats, User
from domain.entities.types import Category, Difficulty, Level

# DTO
from application.dtos.userStats_dtos import UserStatsFilter, UserStatsResponseDTO
from application.dtos.userStats_dtos import UserStatsFilter
from application.dtos.common import DeleteResult

# ---
from typing import List, Optional
from tortoise.exceptions import IntegrityError
from tortoise.transactions import in_transaction


class UserStatsRepository(IUserStatsRepository):

    def __init__(self, level_repository: ILevelRepository):
        self.level_repository = level_repository

    # ==============Lié a une requete utilisateur (dashboard) ========================
    async def get_user_stats(self, user_id: int, **filter) -> Optional[UserStats]:
        """Récupère les stats d'un utilisateur pour une catégorie et difficulté spécifiques"""
        stats_model = (
            await UserStatsModel.filter(user_id=user_id, **filter)
            .first()
            .prefetch_related("user", "category", "difficulty", "level")
        )

        if not stats_model:
            return None

        return self._convert_to_entity(stats_model)

    async def get_all_user_stats(self, user_id: int) -> List[UserStats]:
        """Récupère toutes les stats d'un utilisateur"""
        stats_models = await UserStatsModel.filter(user_id=user_id).prefetch_related(
            "user", "category", "difficulty", "level"
        )

        return [self._convert_to_entity(stats_model) for stats_model in stats_models]

    async def get_stats_for_all_users(self, limit: int = 50) -> List[UserStats]:
        """Récupère les stats de tous les utilisateurs, limité aux {limit} premiers par elo_rating"""
        stats_models = await (
            UserStatsModel.filter(category_id__isnull=True, difficulty_id__isnull=True)
            .prefetch_related("category", "difficulty", "level", "user")
            .order_by("-elo_rating")
            .limit(limit)
        )

        return [self._convert_to_entity(stats_model) for stats_model in stats_models]

    # ==============Jamais lié a une requete direct utilisateur, utilisation interne par le usecase et autres repos ========================
    async def create_user_stats(self, stats: UserStats) -> UserStats:
        """Crée de nouvelles stats pour un utilisateur"""
        try:
            # Validation niveau
            if not stats.level or stats.level.id is None:
                raise ValueError(
                    f"Level est requis pour créer UserStats. Level: {stats.level}"
                )

            stats_model = await UserStatsModel.create(
                user_id=stats.user.id,
                category_id=stats.category.id if stats.category else None,
                difficulty_id=stats.difficulty.id if stats.difficulty else None,
                total_quizzes=stats.total_quizzes,
                total_questions=stats.total_questions,
                total_correct_answers=stats.total_correct_answers,
                total_xp=stats.total_xp,
                level_id=stats.level.id,
                total_time_spent=stats.total_time_spent,
                elo_rating=stats.elo_rating,
            )

            # Recharger avec les relations
            stats_model = await UserStatsModel.get(id=stats_model.id).prefetch_related(
                "user", "category", "difficulty", "level"
            )

            return self._convert_to_entity(stats_model)

        except IntegrityError:
            raise ValueError(
                "Des stats existent déjà pour ce utilisateur/catégorie/difficulté"
            )

    async def update_user_stats(self, stats: UserStats) -> UserStats:
        """Met à jour les stats d'un utilisateur"""
        await UserStatsModel.filter(id=stats.id).update(
            total_quizzes=stats.total_quizzes,
            total_questions=stats.total_questions,
            total_correct_answers=stats.total_correct_answers,
            total_xp=stats.total_xp,
            level_id=stats.level.id,
            total_time_spent=stats.total_time_spent,
            elo_rating=stats.elo_rating,
        )

        # Recharger avec les relations
        stats_model = await UserStatsModel.get(id=stats.id).prefetch_related(
            "user", "category", "difficulty", "level"
        )

        return self._convert_to_entity(stats_model)

    async def upsert_user_stats(self, stats: UserStats) -> UserStats:
        """Créé ou met à jour les stats d'un utilisateur (upsert)"""
        # Validation des IDs
        if stats.user.id is None:
            raise ValueError("L'ID user est requis")

        # Essayer de trouver les stats existantes
        existing_stats = await self.get_user_stats(
            stats.user.id,
            **{
                "category_id": stats.category.id if stats.category else None,
                "difficulty_id": stats.difficulty.id if stats.difficulty else None,
            },
        )

        if existing_stats:
            # Mettre à jour avec l'ID existant
            stats.id = existing_stats.id
            return await self.update_user_stats(stats)
        else:
            # Créer
            return await self.create_user_stats(stats)

    async def bulk_upsert_user_stats(
        self,
        user_id: int,
        stats_to_update: List[UserStats],
        stats_to_create: List[UserStats],
        existing_stats: List[UserStats],
    ) -> List[UserStats]:
        """Upsert en batch pour plusieurs stats - optimisé"""
        if not stats_to_update and not stats_to_create:
            raise ValueError("La liste de stats ne peut pas être vide")

        if not user_id:
            raise ValueError("L'ID user est requis")

        # Récupérer toutes les stats existantes d'un coup
        # existing_map = {
        #     (s.category.id if s.category else None, s.difficulty.id if s.difficulty else None): s
        #     for s in existing_stats
        # }

        # to_create, to_update = [], []

        # for stats in stats_to_update:
        #     key = (stats.category.id if stats.category else None, stats.difficulty.id if stats.difficulty else None)
        #     if key in existing_map:
        #         stats.id = existing_map[key].id
        #         to_update.append(stats)
        #     else:
        #         to_create.append(stats)

        # Bulk create
        created_stats: List[UserStats] = []
        if stats_to_create:
            models_to_create = [self._convert_to_model(s) for s in stats_to_create]
            created_models = await UserStatsModel.bulk_create(models_to_create)
            if created_models:
                created_stats = [
                    self._convert_to_entity(
                        await UserStatsModel.get(id=model.id).prefetch_related(
                            "user", "category", "difficulty", "level"
                        )
                    )
                    for model in created_models
                ]

        # Bulk update
        updated_stats: List[UserStats] = []
        if stats_to_update:
            # Utilisation de bulk_update pour optimiser
            await UserStatsModel.bulk_update(
                [self._convert_to_model(s) for s in stats_to_update],
                fields=[
                    "total_quizzes",
                    "total_questions",
                    "total_correct_answers",
                    "total_xp",
                    "level_id",
                    "total_time_spent",
                    "elo_rating",
                ],
            )
            # Recharger les stats mises à jour
            updated_models = await UserStatsModel.filter(
                id__in=[s.id for s in stats_to_update]
            ).prefetch_related("user", "category", "difficulty", "level")
            updated_stats = [self._convert_to_entity(model) for model in updated_models]
        return created_stats + updated_stats

    def _convert_to_entity(self, stats_model: UserStatsModel) -> UserStats:
        """Convertit un modèle UserStats en entité"""
        # Convertir User
        user = User(
            id=stats_model.user.id,
            username=stats_model.user.username,
            email=stats_model.user.email,
            is_active=stats_model.user.is_active,
            created_at=stats_model.user.created_at,
            updated_at=stats_model.user.updated_at,
        )

        # Convertir Category (peut être None)
        category = None
        if stats_model.category:
            category = Category(
                id=stats_model.category.id,
                name=stats_model.category.name,
                source=stats_model.category.source,
                external_id=stats_model.category.external_id,
                isTag=stats_model.category.isTag,
            )

        # Convertir Difficulty (peut être None)
        difficulty = None
        if stats_model.difficulty:
            difficulty = Difficulty(
                id=stats_model.difficulty.id,
                name=stats_model.difficulty.name,
                xp_factor=stats_model.difficulty.xp_factor,
            )

        # Convertir Level
        level = Level(
            id=stats_model.level.id,
            name=stats_model.level.name,
            min_xp=stats_model.level.min_xp,
            max_xp=stats_model.level.max_xp,
        )

        return UserStats(
            id=stats_model.id,
            user=user,
            category=category,
            difficulty=difficulty,
            total_quizzes=stats_model.total_quizzes,
            total_questions=stats_model.total_questions,
            total_correct_answers=stats_model.total_correct_answers,
            total_xp=stats_model.total_xp,
            level=level,
            total_time_spent=stats_model.total_time_spent,
            elo_rating=stats_model.elo_rating,
        )

    def _convert_to_model(self, stats: UserStats) -> UserStatsModel:
        """Convertit une entité UserStats en modèle"""
        if stats.id is None:
            return UserStatsModel(
                user_id=stats.user.id,
                category_id=stats.category.id if stats.category else None,
                difficulty_id=stats.difficulty.id if stats.difficulty else None,
                total_quizzes=stats.total_quizzes,
                total_questions=stats.total_questions,
                total_correct_answers=stats.total_correct_answers,
                total_xp=stats.total_xp,
                level_id=stats.level.id,
                total_time_spent=stats.total_time_spent,
                elo_rating=stats.elo_rating,
            )
        else:
            return UserStatsModel(
                id=stats.id,
                user_id=stats.user.id,
                category_id=stats.category.id if stats.category else None,
                difficulty_id=stats.difficulty.id if stats.difficulty else None,
                total_quizzes=stats.total_quizzes,
                total_questions=stats.total_questions,
                total_correct_answers=stats.total_correct_answers,
                total_xp=stats.total_xp,
                level_id=stats.level.id,
                total_time_spent=stats.total_time_spent,
                elo_rating=stats.elo_rating,
            )

    #   Delete
    async def delete_user_stats(self, user_id: int, **filter) -> DeleteResult:
        async with in_transaction() as conn:
            conditions = ["user_id = $1"]
            params = [user_id]
            param_index = 2

            for key, value in filter.items():
                if value == None:
                    conditions.append(f"{key} IS NULL")
                else:
                    conditions.append(f"{key} = ${param_index}")
                    params.append(value)
                    param_index += 1

            where_clause = " AND ".join(conditions)
            query = f"DELETE from user_stats WHERE {where_clause} RETURNING id"
            result = await conn.execute_query(query, params)
            deleted_ids = [row["id"] for row in result[1]]
            deleted_count = result[0]

            if deleted_count == 0:
                return DeleteResult(
                    success=False,
                    message="Aucune statistique trouvée à supprimer.",
                    deleted_count=deleted_count,
                )
            else:
                return DeleteResult(
                    success=True,
                    message=f"Suppression de {deleted_count} statistique(s) (IDs: {', '.join(map(str, deleted_ids))}) réussie.",
                    deleted_count=deleted_count,
                )
