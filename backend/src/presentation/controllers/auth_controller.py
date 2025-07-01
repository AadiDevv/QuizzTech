from fastapi import HTTPException
from application.usecases.auth_usecase import AuthUseCase
from application.dtos.user_dtos import UserCreateDTO, UserLoginDTO, RegisterRequest, LoginRequest, UserResponse, TokenResponse
from datetime import datetime

class AuthController:
    """Contrôleur pour l'authentification des utilisateurs avec JWT"""
    
    def __init__(self, auth_usecase: AuthUseCase):
        self.auth_usecase = auth_usecase
    
    async def register(self, request: RegisterRequest) -> TokenResponse:
        """
        Endpoint pour l'inscription d'un nouvel utilisateur
        Retourne un token JWT
        """
        try:
            # Création du DTO à partir de la requête
            user_create_dto = UserCreateDTO(
                username=request.username,
                email=request.email,
                password=request.password
            )
            
            # Appel du use case métier qui retourne user + token
            user, access_token = await self.auth_usecase.register_user(dto=user_create_dto)
            
            # Conversion vers le schéma de réponse utilisateur
            user_response = UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat()
            )
            
            # Retour avec token JWT
            return TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=1800,  # 30 minutes par défaut
                user=user_response
            )
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur serveur lors de l'inscription: {str(e)}")
    
    async def login(self, request: LoginRequest) -> TokenResponse:
        """
        Endpoint pour la connexion d'un utilisateur
        Retourne un token JWT
        """
        try:
            # Création du DTO à partir de la requête
            user_login_dto = UserLoginDTO(
                email=request.email,
                password=request.password
            )
            
            # Appel du use case métier qui retourne user + token
            user, access_token = await self.auth_usecase.login_user(dto=user_login_dto)
            
            # Conversion vers le schéma de réponse utilisateur
            user_response = UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat()  # On pourrait récupérer la vraie date depuis la BDD
            )
            
            # Retour avec token JWT
            return TokenResponse(
                access_token=access_token,
                token_type="bearer",
                expires_in=1800,  # 30 minutes par défaut
                user=user_response
            )
            
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))  # 401 pour authentification échouée
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur serveur lors de la connexion: {str(e)}") 