from typing import Optional
from application.interfaces.user_repository_interface import UserRepositoryInterface
from domain.entities.user import User
from infrastructure.models.tortoise_models import User as UserModel

class UserRepository(UserRepositoryInterface):
    """Repository concret pour la gestion des utilisateurs avec Tortoise ORM"""
    
    async def create_user(self, username: str, email: str, password_hash: str) -> User:
        """Crée un nouvel utilisateur en base de données"""
        user_model = await UserModel.create(
            username=username,
            email=email,
            password_hash=password_hash
        )
        
        # Conversion du modèle Tortoise vers l'entité domaine
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email
        )
    
    async def find_by_email(self, email: str) -> Optional[User]:
        """Trouve un utilisateur par son email"""
        user_model = await UserModel.filter(email=email).first()
        
        if not user_model:
            return None
            
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email
        )
    
    async def find_by_username(self, username: str) -> Optional[User]:
        """Trouve un utilisateur par son nom d'utilisateur"""
        user_model = await UserModel.filter(username=username).first()
        
        if not user_model:
            return None
            
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email
        )
    
    async def find_by_id(self, user_id: int) -> Optional[User]:
        """Trouve un utilisateur par son ID"""
        user_model = await UserModel.filter(id=user_id).first()
        
        if not user_model:
            return None
            
        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email
        )
    
    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe pour la vérification (méthode utilitaire)"""
        user_model = await UserModel.filter(email=email).first()
        return user_model.password_hash if user_model else None 