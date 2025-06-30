from abc import ABC, abstractmethod
from typing import Optional
from domain.entities.user import User

class UserRepositoryInterface(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite des utilisateurs
    Le use case sait qu'il peut gérer les utilisateurs sans connaître l'implémentation
    """
    
    @abstractmethod
    async def create_user(self, username: str, email: str, password_hash: str) -> User:
        """Crée un nouvel utilisateur"""
        pass
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Trouve un utilisateur par son email"""
        pass
    
    @abstractmethod
    async def find_by_username(self, username: str) -> Optional[User]:
        """Trouve un utilisateur par son nom d'utilisateur"""
        pass
    
    @abstractmethod
    async def find_by_id(self, user_id: int) -> Optional[User]:
        """Trouve un utilisateur par son ID"""
        pass
    
    @abstractmethod
    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe pour la vérification"""
        pass 