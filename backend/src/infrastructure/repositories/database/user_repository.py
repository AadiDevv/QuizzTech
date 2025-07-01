from domain.entities.user import User
from infrastructure.models.tortoise_models import User as UserModel
from application.interfaces.user_repository_interface import UserRepositoryInterface
from typing import Optional
from tortoise.exceptions import IntegrityError


class UserRepository(UserRepositoryInterface):
    """ Repository pour la gestion des utilisateurs """

    async def find_by_id(self,user_id:str) -> Optional[User]:
        user_model = await UserModel.get_or_none(id=user_id)
        if user_model is None:
            return None
        return User(
            id=user_model.id,
            email=user_model.email,
            username=user_model.username,
        )

    async def find_by_email(self, email: str) -> Optional[User]:
        
        user_model = await UserModel.get_or_none(email=email)
        if user_model is None:
            return None
        return User(
            id=user_model.id,
            email=user_model.email,
            username=user_model.username,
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
  
    async def create_user(self, user_entity: User, password_hash: str) -> User:
        """
        Crée un utilisateur en base à partir d'une entité métier
        """
        try:
            user_model = await UserModel.create(
                email=user_entity.email,
                username=user_entity.username,
                password_hash=password_hash,
                is_active=user_entity.is_active
            )
            
        except IntegrityError as e:
            # On inspecte le message d'erreur pour voir si c'est bien l'unicité de l'email
            if "unique constraint" in str(e).lower() and "email" in str(e).lower():
                raise ValueError("Email déjà utilisé")
            # On peut aussi vérifier pour username si besoin
            elif "unique constraint" in str(e).lower() and "username" in str(e).lower():
                raise ValueError("Nom d'utilisateur déjà utilisé")
            # Sinon, on relance l'exception d'origine
            raise

        # Retourner une entité métier avec l'ID généré
        return User(
            username=user_model.username,
            email=user_model.email,
            id=user_model.id,
            is_active=user_model.is_active,
            created_at=user_model.created_at,
            updated_at=user_model.updated_at
        )
    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe pour la vérification (méthode utilitaire)"""
        user_model = await UserModel.filter(email=email).first()
        return user_model.password_hash if user_model else None 

