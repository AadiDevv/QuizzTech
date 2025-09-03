from tortoise import transactions
from domain.interfaces.type_repository_interface import ITypeRepository
from application.dtos.common import DeleteResult
from infrastructure.models.tortoise_models import (
    Category as CategoryModel,
    Difficulty as DifficultyModel,
)
from domain.entities.types import Category, Difficulty
from typing import List, Optional
from tortoise.functions import Count
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from tortoise.exceptions import DoesNotExist


class TypeRepository(ITypeRepository):
    # === Category ===
    #   Read

    async def cat_find_all(self, user_id: Optional[int] = None) -> List[Category]:
        if user_id:
            # Requête avec comptage des attempts par catégorie pour cet utilisateur
            categories_with_count = await CategoryModel.all().annotate(
                attempt_count=Count("attempts", _filter=Q(attempts__user_id=user_id))
            )

            return [
                Category(
                    id=category.id,
                    name=category.name,
                    source=category.source,
                    isTag=category.isTag,
                    external_id=category.external_id,
                    user_attemps_nb=getattr(category, "attempt_count", 0),
                )
                for category in categories_with_count
            ]
        else:
            # Sans user_id, pas de comptage
            categories = await CategoryModel.all()
            return [
                Category(
                    id=category.id,
                    name=category.name,
                    source=category.source,
                    isTag=category.isTag,
                    external_id=category.external_id,
                )
                for category in categories
            ]

    async def cat_find_by_id(self, category_id: int) -> Optional[Category]:
        category = await CategoryModel.get_or_none(id=category_id)
        return (
            Category(
                id=category.id,
                name=category.name,
                source=category.source,
                external_id=category.external_id,
                isTag=getattr(
                    category, "isTag", False
                ),  # Valeur par défaut si le champ n'existe pas
            )
            if category
            else None
        )

    #   Create
    async def cat_create(self, category: Category) -> Category:
        category_model = await CategoryModel.create(
            name=category.name,
            source=category.source,
            external_id=category.external_id,
            isTag=category.isTag,
        )
        return Category(
            id=category_model.id,
            name=category_model.name,
            source=category_model.source,
            external_id=category_model.external_id,
            isTag=category_model.isTag,
        )

    #   Update
    async def cat_update(self, category: Category) -> Optional[Category]:
        async with in_transaction() as conn:

            rows = await conn.execute_query(
                """
                UPDATE categories
                SET name = $1, source = $2, external_id = $3 
                WHERE id = $4
                RETURNING id, name, source, external_id
                """,
                [category.name, category.source, category.external_id, category.id],
            )

            if (
                rows[0] > 0
            ):  # row[0] = [{"id": 1, "name": "Nouveau nom", "source": "trivia", "external_id": "math_1"}]
                cat = rows[1][
                    0
                ]  # row[0][0] = {"id": 1, "name": "Nouveau nom", "source": "trivia", "external_id": "math_1"}
                return Category(
                    id=cat["id"],
                    name=cat["name"],
                    source=cat["source"],
                    external_id=cat["external_id"],
                    isTag=cat.get("isTag", False),
                )
            return None

    #   Delete
    async def cat_delete(self, category_names: List[str]) -> DeleteResult:
        async with in_transaction() as conn:
            result = await conn.execute_query(
                """
                DELETE FROM categories 
                WHERE name = ANY($1)
                RETURNING id,name
                """,
                [category_names],
            )
            deleted_count = result[0]
            return DeleteResult(
                success=deleted_count > 0,
                message=(
                    f"Categories {', '.join(row['name'] for row in result[1])} deleted successfully"
                    if deleted_count > 0
                    else "No categories found to delete"
                ),
                deleted_count=deleted_count,
            )

    # === Difficulty ===
    #   Read
    async def diff_find_all(self, user_id: Optional[int] = None) -> List[Difficulty]:
        if user_id:
            difficulties = await DifficultyModel.all().annotate(
                attempt_count=Count("attempts", _filter=Q(attempts__user_id=user_id))
            )
        else:
            difficulties = await DifficultyModel.all()

        return [
            Difficulty(
                id=difficulty.id,
                name=difficulty.name,
                xp_factor=difficulty.xp_factor,
                user_attemps_nb=(
                    getattr(difficulty, "attempt_count", 0) if user_id else None
                ),
            )
            for difficulty in difficulties
        ]

    async def diff_find_by_id(self, difficulty_id: int) -> Optional[Difficulty]:
        difficulty = await DifficultyModel.get_or_none(id=difficulty_id)
        return (
            Difficulty(
                id=difficulty.id, name=difficulty.name, xp_factor=difficulty.xp_factor
            )
            if difficulty
            else None
        )

    #   Create
    async def diff_create_difficulty(self, difficulty: Difficulty) -> Difficulty:
        difficulty_model = await DifficultyModel.create(
            name=difficulty.name, xp_factor=difficulty.xp_factor
        )
        return Difficulty(
            id=difficulty_model.id,
            name=difficulty_model.name,
            xp_factor=difficulty_model.xp_factor,
        )

    #   Update
    async def diff_update(self, diffculty: Difficulty) -> Optional[Difficulty]:
        async with in_transaction() as conn:
            row = await conn.execute_query(
                """
                UPDATE difficulties
                SET name = $1, xp_factor = $2
                WHERE id = $3
                RETURNING id, name, xp_factor
                """,
                [diffculty.name, diffculty.xp_factor, diffculty.id],
            )
            if row[0] > 0:
                diff = row[1][0]
                return Difficulty(
                    id=diff["id"], name=diff["name"], xp_factor=diff["xp_factor"]
                )
            return None

    #   Delete
    async def diff_delete(self, difficulty_names: List[str]) -> DeleteResult:
        async with in_transaction() as conn:
            result = await conn.execute_query(
                """
                DELETE FROM difficulties
                WHERE name = ANY($1)
                RETURNING name, id
                """,
                [difficulty_names],
            )
            deleted_count = len(result)
            return DeleteResult(
                success=deleted_count > 0,
                message=(
                    f"Difficulties {', '.join(row['name'] for row in result[1])} deleted successfully"
                    if deleted_count > 0
                    else "No difficulties found to delete"
                ),
                deleted_count=deleted_count,
            )
