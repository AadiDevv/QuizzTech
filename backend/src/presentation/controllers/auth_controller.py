from fastapi import HTTPException
from application.usecases.auth_usecase import AuthUseCase
from application.dtos.user_dtos import (
    UserCreateDTO,
    UserLoginDTO,
    UserReadDTO,
    UserUpdateDTO,
    TokenResponse,
    UserReadDTO,
)
from datetime import datetime


class AuthController:
    """Contrôleur pour l'authentification des utilisateurs avec JWT"""

    def __init__(self, auth_usecase: AuthUseCase):
        self.auth_usecase = auth_usecase

    async def register(self, request: UserCreateDTO) -> TokenResponse:
        """
        Endpoint pour l'inscription d'un nouvel utilisateur
        Retourne un token JWT
        """
        try:
            # Appel du use case métier qui retourne user + token
            user, access_token = await self.auth_usecase.register_user(request)

            # Conversion vers le schéma de réponse utilisateur
            user_response = UserReadDTO(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat(),
                is_admin=user.is_admin or False,
            )

            # Retour avec token JWT
            return TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=1800,  # 30 minutes par défaut
                user=user_response,
                is_admin=user.is_admin or False,
            )

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur serveur lors de l'inscription: {str(e)}",
            )

    async def login(self, user_login_dto: UserLoginDTO) -> TokenResponse:
        """
        Endpoint pour la connexion d'un utilisateur
        Retourne un token JWT
        """
        try:

            # Appel du use case métier qui retourne user + token
            user, access_token = await self.auth_usecase.login_user(user_login_dto)

            # Conversion vers le schéma de réponse utilisateur
            user_response = UserReadDTO(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat(),  # On pourrait récupérer la vraie date depuis la BDD
                is_admin=user.is_admin or False,
            )

            # Retour avec token JWT
            return TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=1800,  # 30 minutes par défaut
                user=user_response,
            )

        except ValueError as e:
            raise HTTPException(
                status_code=401, detail=str(e)
            )  # 401 pour authentification échouée
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Erreur serveur lors de la connexion: {str(e)}"
            )

    async def update_profile(
        self, user_id: int, update_dto: UserUpdateDTO
    ) -> UserReadDTO:
        """
        Endpoint pour mettre à jour le profil d'un utilisateur
        """
        try:
            # Appel du use case métier
            updated_user = await self.auth_usecase.update_user_profile(
                user_id, update_dto
            )

            # Conversion vers le schéma de réponse
            return UserReadDTO(
                id=updated_user.id,
                username=updated_user.username,
                email=updated_user.email,
                is_active=updated_user.is_active,
                created_at=datetime.now().isoformat(),
                is_admin=updated_user.is_admin or False,
            )

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur serveur lors de la mise à jour: {str(e)}",
            )

    async def delete_user(self, user_id: int) -> dict:
        """
        Endpoint pour supprimer un utilisateur
        """
        try:
            return await self.auth_usecase.delete_user(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur serveur lors de la suppression: {str(e)}",
            )
