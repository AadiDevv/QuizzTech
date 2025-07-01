from application.interfaces.category_repository_interface import ICategoryRepository
from infrastructure.models.tortoise_models import Category as CategoryModel
from domain.entities.types import Category
from typing import List, Optional

class CategoryRepository(ICategoryRepository):
    
    async def find_all(self) -> List[Category]:
        categories = await CategoryModel.all()
        return [Category(id=category.id, name=category.name) for category in categories]
        
    async def find_by_id(self, category_id: int) -> Optional[Category]:
        category = await CategoryModel.get_or_none(id=category_id)
        return Category(id=category.id, name=category.name) if category else None
    
    async def create_category(self, category: Category) -> Category:
        category_model = await CategoryModel.create(name=category.name)
        return Category(id=category_model.id, name=category_model.name)