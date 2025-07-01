from unicodedata import category
from application.interfaces.category_repository_interface import ICategoryRepository
from domain.entities.types import Category
from application.dtos.types_dtos import CategoryCreateDTO
import uuid

class TypesUseCase:
    def __init__(self,category_repository:ICategoryRepository):
        self.category_repository = category_repository

    async def get_categories(self):
        return await self.category_repository.find_all()

    async def create_category(self,dto:CategoryCreateDTO) -> Category:
        category = Category(id=None,name=dto.name)
        await self.category_repository.create_category(category)
        return category