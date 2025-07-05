from application.interfaces.type_repository_interface import ITypeRepository
from infrastructure.models.tortoise_models import (
    Category as CategoryModel,
    Difficulty as DifficultyModel,
)
from domain.entities.types import Category, Difficulty
from typing import List, Optional


class TypeRepository(ITypeRepository):

    async def cat_find_all(self) -> List[Category]:
        categories = await CategoryModel.all()
        return [
            Category(
                id=category.id,
                name=category.name,
                source=category.source,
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
            )
            if category
            else None
        )

    async def cat_create_category(self, category: Category) -> Category:
        category_model = await CategoryModel.create(
            name=category.name, source=category.source, external_id=category.external_id
        )
        return Category(
            id=category_model.id,
            name=category_model.name,
            source=category_model.source,
            external_id=category_model.external_id,
        )

    async def diff_find_all(self) -> List[Difficulty]:
        difficulties = await DifficultyModel.all()
        return [
            Difficulty(
                id=difficulty.id, name=difficulty.name, xp_factor=difficulty.xp_factor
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

    async def diff_create_difficulty(self, difficulty: Difficulty) -> Difficulty:
        difficulty_model = await DifficultyModel.create(
            name=difficulty.name, xp_factor=difficulty.xp_factor
        )
        return Difficulty(
            id=difficulty_model.id,
            name=difficulty_model.name,
            xp_factor=difficulty_model.xp_factor,
        )
