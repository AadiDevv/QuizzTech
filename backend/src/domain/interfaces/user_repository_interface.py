from abc import ABC, abstractmethod
from typing import List, Dict, Any
from domain.entities.user import User
from typing import Optional
from application.dtos.common import DeleteResult


class IUserRepository(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite
    Le use case sait qu'il peut demander des questions sans connaître l'implémentation
    """

    @abstractmethod
    async def find_by_id(self, user_id: int) -> Optional[User]:
        """Récupère un utilisateur par son ID"""
        pass

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Récupère un utilisateur par son email"""
        pass

    @abstractmethod
    async def create_user(self, user_entity: User, password_hash: str) -> User:
        """Crée un nouvel utilisateur en base de données"""
        pass

    @abstractmethod
    async def find_by_username(self, username: str) -> Optional[User]:
        """Récupère un utilisateur par son username"""
        pass

    @abstractmethod
    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe d'un utilisateur"""
        pass

    @abstractmethod
    async def update_user(self, user: User) -> User:
        """Met à jour un utilisateur"""
        pass

    @abstractmethod
    async def delete_user(self, user_id: int) -> DeleteResult:
        """Supprime un utilisateur par son ID"""
        pass
