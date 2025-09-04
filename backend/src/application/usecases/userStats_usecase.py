# Interface
from domain.interfaces.user_stats_repository_interface import IUserStatsRepository
from domain.interfaces.level_repository_interface import ILevelRepository

# Entity
from domain.entities.user import UserQuizAttempt, User, UserStats

# DTO
from application.dtos.userStats_dtos import UserStatsResponseDTO
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO

# ---
from typing import Optional, List, Dict, Union


class UserStatsUseCase:
    def __init__(
        self,
        user_stats_repo: IUserStatsRepository,
        level_repo: ILevelRepository,
    ):
        self.user_stats_repo = user_stats_repo
        self.level_repo = level_repo

    # ============== Lié a une requete utilisateur (dashboard) ========================
    async def get_user_stats(
        self, user_id: int, **filter
    ) -> Optional[UserStatsResponseDTO]:
        stats = await self.user_stats_repo.get_user_stats(user_id, **filter)

        if stats:
            return self._convert_to_dto_response(stats)
        return None

    async def get_all_user_stats(self, user_id: int) -> List[UserStatsResponseDTO]:
        stats = await self.user_stats_repo.get_all_user_stats(user_id)
        return [self._convert_to_dto_response(stat) for stat in stats]

    async def get_stats_for_all_users(self) -> List[UserStatsResponseDTO]:
        users_stat = await self.user_stats_repo.get_stats_for_all_users()
        return [self._convert_to_dto_response(stat) for stat in users_stat]

    # ==============Lié aux user attempts, mais pas lié a une requête direct utilisateur ========================
    async def update_all_user_stats(
        self, attempt: UserQuizAttempt, total_questions_in_quiz: int
    ):
        """Met à jour toutes les stats agrégées - simple et performant"""
        stats_configs = [
            (attempt.category.id, attempt.difficulty.id),  # spécifique
            (attempt.category.id, None),  # par catégorie
            (None, attempt.difficulty.id),  # par difficulté
            (None, None),  # global
        ]

        # Optimisation : récupérer toutes les stats existantes d'un coup
        existing_stats = await self.user_stats_repo.get_all_user_stats(attempt.user.id)

        # Préparer toutes les stats à upsert
        stats_to_create = []
        stats_to_update = []
        for category_id, difficulty_id in stats_configs:
            prepared_stat = await self._prepare_single_stat(
                attempt,
                total_questions_in_quiz,
                category_id,
                difficulty_id,
                existing_stats,
            )
            if prepared_stat["is_created"]:
                stats_to_create.append(prepared_stat["stat"])
            else:
                stats_to_update.append(prepared_stat["stat"])

        # Bulk upsert final
        await self.user_stats_repo.bulk_upsert_user_stats(
            attempt.user.id, stats_to_update, stats_to_create, existing_stats
        )

    async def _prepare_single_stat(
        self,
        attempt: UserQuizAttempt,
        total_questions_in_quiz: int,
        category_id: Optional[int],
        difficulty_id: Optional[int],
        existing_stats: List[UserStats],
    ) -> dict:
        """
        Prépare une stat spécifique :
        - Si la stat existe → on la met à jour avec l'attempt via sa méthode entité
        - Sinon → on la crée de zéro
        """
        if attempt.user.id is None:
            raise ValueError("L'ID utilisateur est requis pour mettre à jour les stats")

        response_object: Dict[str, Union[UserStats, bool, None]] = {
            "stat": None,
            "is_created": False,
        }
        # Chercher si cette combinaison category/difficulty existe déjà dans le cache
        existing = next(
            (
                s
                for s in existing_stats
                if (s.category.id if s.category else None) == category_id
                and (s.difficulty.id if s.difficulty else None) == difficulty_id
            ),
            None,
        )

        if existing:
            # La stat existe → on la met à jour avec l'attempt grâce à sa méthode entité
            response_object["stat"] = existing.add_quiz_attempt(
                attempt, total_questions_in_quiz
            )
        else:
            # La stat n'existe pas → on la crée de zéro avec l'attempt
            default_level = await self.level_repo.get_default_level()

            response_object["stat"] = UserStats.create_new_stats(
                user=attempt.user,
                category=attempt.category if category_id is not None else None,
                difficulty=attempt.difficulty if difficulty_id is not None else None,
                level=default_level,
                attempt=attempt,
                total_questions_in_quiz=total_questions_in_quiz,
            )
            response_object["is_created"] = True
        # Recalculer niveau
        if response_object["stat"] and isinstance(response_object["stat"], UserStats):
            new_level = await self.level_repo.get_level_by_xp(
                response_object["stat"].total_xp
            )
            if new_level:
                response_object["stat"].level = new_level

        return response_object

    # ============== Suppression ========================
    async def delete_user_stats(self, user_id: int, **filters) -> dict:
        """
        Supprime les statistiques d'un utilisateur avec filtres optionnels
        - Sans filtre → supprime toutes les stats de l'utilisateur
        - Avec category_id → supprime les stats pour une catégorie
        - Avec difficulty_id → supprime les stats pour une difficulté
        - Avec les deux → supprime les stats spécifiques
        """
        # Supprimer via le repository (passer tous les filtres, même les None)
        delete_result = await self.user_stats_repo.delete_user_stats(user_id, **filters)

        # Convertir en réponse appropriée pour l'API
        return {
            "success": delete_result.success,
            "message": delete_result.message,
            "deleted_count": delete_result.deleted_count,
        }

    # ============== Methodes utilitaires ========================
    def _convert_to_dto_response(self, stats: UserStats) -> UserStatsResponseDTO:
        return UserStatsResponseDTO(
            user_id=stats.user.id,
            username=stats.user.username,
            category=(
                CategoryResponseDTO(
                    id=stats.category.id,
                    name=stats.category.name,
                    source=stats.category.source,
                    external_id=stats.category.external_id,
                    isTag=stats.category.isTag,
                    user_attemps_nb=stats.category.user_attemps_nb,
                )
                if stats.category
                else None
            ),
            difficulty=(
                DifficultyResponseDTO(
                    id=stats.difficulty.id,
                    name=stats.difficulty.name,
                    xp_factor=stats.difficulty.xp_factor,
                    user_attemps_nb=stats.difficulty.user_attemps_nb,
                )
                if stats.difficulty
                else None
            ),
            total_quizzes=stats.total_quizzes,
            total_questions=stats.total_questions,
            total_correct_answers=stats.total_correct_answers,
            total_xp=stats.total_xp,
            level_name=stats.level.name,
            ratio_correct_answers=stats.ratio_correct_answers(),
            performance_rating=stats.performance_rating(),
            average_time_per_question=stats.average_time_per_question(),
            average_time_per_quiz=stats.average_time_per_quiz(),
            elo_rating=stats.elo_rating,
        )
