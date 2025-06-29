from abc import ABC, abstractmethod
from typing import List, Dict, Any
from domain.entities.user import User

class UserRepoInterface(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite
    Le use case sait qu'il peut demander des questions sans connaître l'implémentation
    """
    
    @abstractmethod
    async def get_user_by_id(self, user_id: str) -> User:
        """Récupère un utilisateur par son ID"""
        pass
    
    @abstractmethod
    async def get_user_by_email(self, email: str) -> User:
        """Récupère un utilisateur par son email"""
        pass
    
