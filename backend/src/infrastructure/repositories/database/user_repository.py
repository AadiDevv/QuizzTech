from domain.entities.user import User
from infrastructure.models.tortoise_models import User as UserModel
from domain.interfaces.user_repository_interface import IUserRepository
from typing import Optional
from tortoise.exceptions import IntegrityError
from application.dtos.common import DeleteResult
from tortoise.transactions import in_transaction


class UserRepository(IUserRepository):
    """Repository pour la gestion des utilisateurs"""

    #   Read
    async def find_by_id(self, user_id: int) -> Optional[User]:
        user_model = await UserModel.get_or_none(id=user_id)
        if user_model is None:
            return None
        return User(
            id=user_model.id,
            email=user_model.email,
            username=user_model.username,
            is_admin=user_model.is_admin or False,
        )

    async def find_by_email(self, email: str) -> Optional[User]:

        user_model = await UserModel.get_or_none(email=email)
        if user_model is None:
            return None
        return User(
            id=user_model.id,
            email=user_model.email,
            username=user_model.username,
            is_admin=user_model.is_admin or False,
        )

    async def find_by_username(self, username: str) -> Optional[User]:
        """Trouve un utilisateur par son nom d'utilisateur"""
        user_model = await UserModel.filter(username=username).first()

        if not user_model:
            return None

        return User(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email,
            is_admin=user_model.is_admin or False,
        )

    #   Create
    async def create_user(self, user_entity: User, password_hash: str) -> User:
        """
        Crée un utilisateur en base à partir d'une entité métier
        """
        try:
            user_model = await UserModel.create(
                email=user_entity.email,
                username=user_entity.username,
                password_hash=password_hash,
                is_active=user_entity.is_active,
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
            updated_at=user_model.updated_at,
        )

    async def get_password_hash(self, email: str) -> Optional[str]:
        """Récupère le hash du mot de passe pour la vérification (méthode utilitaire)"""
        user_model = await UserModel.filter(email=email).first()
        return user_model.password_hash if user_model else None

    async def update_user(self, user: User) -> User:
        """Met à jour un utilisateur"""
        user_model = await UserModel.get(id=user.id)

        # Mise à jour des champs
        user_model.email = user.email
        user_model.username = user.username
        if hasattr(user, "is_active"):
            user_model.is_active = user.is_active

        await user_model.save()

        return User(
            id=user_model.id,
            email=user_model.email,
            username=user_model.username,
            is_active=user_model.is_active,
            created_at=user_model.created_at,
            updated_at=user_model.updated_at,
            is_admin=user_model.is_admin or False,
        )

    async def delete_user(self, user_id: int) -> DeleteResult:
        async with in_transaction() as conn:
            result = await conn.execute_query(
                """
                DELETE FROM users
                WHERE id = $1
                RETURNING id
                """,
                [user_id],
            )
            deleted_count = result[0]
            print("Résultat de la requête DELETE :", result)
            # Résultat de la requête DELETE : (1, [<Record id=11>])
            return DeleteResult(
                success=deleted_count > 0,
                message=(
                    f"User (ID: {', '.join(str(register['id']) for register in result[1])}) deleted successfully"
                    if deleted_count > 0
                    else f"User (ID: {user_id}) not found"
                ),
                deleted_count=deleted_count,
            )
