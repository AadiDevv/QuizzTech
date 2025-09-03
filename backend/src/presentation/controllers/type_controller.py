from application.usecases.types_usecase import TypeUseCase
from application.dtos.types_dtos import (
    CategoryCreateDTO,
    DifficultyCreateDTO,
    CategoryGetDTO,
    CategoryResponseDTO,
    DifficultyResponseDTO,
)
from typing import Optional, List


class TypeController:
    def __init__(self, types_usecase: TypeUseCase):
        self.types_usecase = types_usecase

    async def get_categories(
        self, user: Optional[int] = None
    ) -> List[CategoryResponseDTO]:
        return await self.types_usecase.get_categories(user)

    async def get_difficulties(
        self, user: Optional[int] = None
    ) -> List[DifficultyResponseDTO]:
        return await self.types_usecase.get_difficulties(user)

    # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
    async def create_category(self, dto: CategoryCreateDTO):
        return await self.types_usecase.create_category(dto)
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py

    async def create_difficulty(self, dto: DifficultyCreateDTO):
        return await self.types_usecase.create_difficulty(dto)

    # ============== Suppression ========================
    async def delete_categories(self, category_names: List[str]) -> dict:
        """Supprime des catégories par leurs noms"""
        return await self.types_usecase.delete_categories(category_names)

    async def delete_difficulties(self, difficulty_names: List[str]) -> dict:
        """Supprime des difficultés par leurs noms"""
        return await self.types_usecase.delete_difficulties(difficulty_names)
