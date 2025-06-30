from abc import ABC, abstractmethod
from typing import List, Dict, Any
from domain.entities.user import User
from application.dtos.user_dtos import UserCreateDTO
from typing import Optional
class UserRepositoryInterface(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite
    Le use case sait qu'il peut demander des questions sans connaître l'implémentation
    """
    
    @abstractmethod
    async def find_by_id(self, user_id: str) -> User:
        """Récupère un utilisateur par son ID"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: str) -> User:
        """Récupère un utilisateur par son email"""
        pass
    @abstractmethod
    async def create_user(self, dto: UserCreateDTO) -> User:
        """Crée un nouvel utilisateur en base de données"""
        pass

    @abstractmethod
    async def find_by_username(self, username: str) -> User:
        """Récupère un utilisateur par son username"""
        pass

    @abstractmethod
    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe d'un utilisateur"""
        pass
