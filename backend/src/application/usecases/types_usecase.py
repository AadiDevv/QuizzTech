from unicodedata import category
from application.interfaces.type_repository_interface import ITypeRepository
from domain.entities.types import Category, Difficulty
from application.dtos.types_dtos import CategoryCreateDTO, DifficultyCreateDTO
import uuid


class TypeUseCase:
    def __init__(self, type_repository: ITypeRepository):
        self.type_repository = type_repository

    async def get_categories(self):
        return await self.type_repository.cat_find_all()

    async def create_category(self, dto: CategoryCreateDTO) -> Category:
        category = Category(
            id=None, name=dto.name, source=dto.source, external_id=dto.external_id
        )
        await self.type_repository.cat_create_category(category)
        return category
        # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py

    async def get_difficulties(self):
        return await self.type_repository.diff_find_all()

    async def create_difficulty(self, dto: DifficultyCreateDTO) -> Difficulty:
        difficulty = Difficulty(id=None, name=dto.name, xp_factor=dto.xp_factor)
        difficultyResponse = await self.type_repository.diff_create_difficulty(
            difficulty
        )
        return difficultyResponse
        # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py
