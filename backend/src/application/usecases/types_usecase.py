from unicodedata import category
from domain.interfaces.type_repository_interface import ITypeRepository
from domain.entities.types import Category, Difficulty
from application.dtos.types_dtos import (
    CategoryCreateDTO,
    DifficultyCreateDTO,
    CategoryResponseDTO,
    DifficultyResponseDTO,
)
import uuid
from typing import List, Optional


class TypeUseCase:
    def __init__(self, type_repository: ITypeRepository):
        self.type_repository = type_repository

    async def get_categories(
        self, user: Optional[int] = None
    ) -> List[CategoryResponseDTO]:
        cats = await self.type_repository.cat_find_all(user)
        return [
            CategoryResponseDTO(
                id=cat.id,
                name=cat.name,
                source=cat.source,
                isTag=cat.isTag,
                external_id=cat.external_id,
                user_attemps_nb=cat.user_attemps_nb,
            )
            for cat in cats
        ]

    async def create_category(self, dto: CategoryCreateDTO) -> Category:
        category = Category(
            id=0,
            name=dto.name,
            source=dto.source,
            external_id=dto.external_id,
            isTag=False,
        )
        await self.type_repository.cat_create(category)
        return category
        # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py

    async def get_difficulties(
        self, user: Optional[int] = None
    ) -> List[DifficultyResponseDTO]:
        diffs = await self.type_repository.diff_find_all(user)
        return [
            DifficultyResponseDTO(
                id=diff.id,
                name=diff.name,
                xp_factor=diff.xp_factor,
                user_attemps_nb=diff.user_attemps_nb,
            )
            for diff in diffs
        ]

    async def create_difficulty(self, dto: DifficultyCreateDTO) -> Difficulty:
        difficulty = Difficulty(id=0, name=dto.name, xp_factor=dto.xp_factor)
        difficultyResponse = await self.type_repository.diff_create_difficulty(
            difficulty
        )
        return difficultyResponse
        # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py

    # ============== Suppression ========================
    async def delete_categories(self, category_names: List[str]) -> dict:
        """
        Supprime des catégories par leurs noms
        """
        delete_result = await self.type_repository.cat_delete(category_names)

        return {
            "success": delete_result.success,
            "message": delete_result.message,
            "deleted_count": delete_result.deleted_count,
        }

    async def delete_difficulties(self, difficulty_names: List[str]) -> dict:
        """
        Supprime des difficultés par leurs noms
        """
        delete_result = await self.type_repository.diff_delete(difficulty_names)

        return {
            "success": delete_result.success,
            "message": delete_result.message,
            "deleted_count": delete_result.deleted_count,
        }
