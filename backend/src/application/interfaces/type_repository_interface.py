from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.types import Category, Difficulty


class ITypeRepository(ABC):
    @abstractmethod
    async def cat_find_all(self, user : Optional[int]) -> List[Category]:
        """Récupère toutes les catégories"""
        pass

    @abstractmethod
    async def cat_find_by_id(self, category_id: int) -> Optional[Category]:
        """Récupère une catégorie par son ID"""
        pass

    @abstractmethod
    async def cat_create_category(self, category: Category) -> Category:
        """Crée une nouvelle catégorie"""
        pass
        # -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
        # /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py

    @abstractmethod
    async def diff_find_all(self, user_id: Optional[int] = None) -> List[Difficulty]:
        """Récupère toutes les difficultés"""
        pass

    @abstractmethod
    async def diff_find_by_id(self, difficulty_id: int) -> Optional[Difficulty]:
        """Récupère une difficulté par son ID"""
        pass

    @abstractmethod
    async def diff_create_difficulty(self, difficulty: Difficulty) -> Difficulty:
        """Crée une nouvelle difficulté"""
        pass
