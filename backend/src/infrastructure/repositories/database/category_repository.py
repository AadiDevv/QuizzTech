from application.interfaces.type_repository_interface import ITypeRepository
from infrastructure.models.tortoise_models import (
    Category as CategoryModel,
    Difficulty as DifficultyModel,
)
from domain.entities.types import Category, Difficulty
from typing import List, Optional
from tortoise.functions import Count
from tortoise.expressions import Q


class TypeRepository(ITypeRepository):

    async def cat_find_all(self, user_id: Optional[int] = None) -> List[Category]:
        if user_id:
            # Requête avec comptage des attempts par catégorie pour cet utilisateur
            categories_with_count = await CategoryModel.all().annotate(
                attempt_count=Count('attempts', _filter=Q(attempts__user_id=user_id))
            )
            
            return [
                Category(
                    id=category.id,
                    name=category.name,
                    source=category.source,
                    external_id=category.external_id,
                    user_attemps_nb=getattr(category, 'attempt_count', 0)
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

    async def diff_find_all(self, user_id: Optional[int] = None) -> List[Difficulty]:
        if user_id:
            difficulties = await DifficultyModel.all().annotate(
                attempt_count=Count('attempts', _filter=Q(attempts__user_id=user_id))
            )
        else:
            difficulties = await DifficultyModel.all()
            
        return [
            Difficulty(
                id=difficulty.id,
                name=difficulty.name,
                xp_factor=difficulty.xp_factor,
                user_attemps_nb=getattr(difficulty, 'attempt_count', 0) if user_id else None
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
