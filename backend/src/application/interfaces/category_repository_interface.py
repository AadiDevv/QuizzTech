from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.types import Category

class ICategoryRepository(ABC):
    @abstractmethod
    async def find_all(self) -> List[Category]:
        """Récupère toutes les catégories"""
        pass
    
    @abstractmethod
    async def find_by_id(self, category_id: int) -> Optional[Category]:
        """Récupère une catégorie par son ID"""
        pass
    
    @abstractmethod
    async def create_category(self, category: Category) -> Category:
        """Crée une nouvelle catégorie"""
        pass