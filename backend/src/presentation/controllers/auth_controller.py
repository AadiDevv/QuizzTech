from fastapi import HTTPException
from application.usecases.auth_usecase import AuthUseCase
from presentation.schemas.request_models import RegisterRequest, LoginRequest, UserResponse
from datetime import datetime

class AuthController:
    """Contrôleur pour l'authentification des utilisateurs"""
    
    def __init__(self, auth_usecase: AuthUseCase):
        self.auth_usecase = auth_usecase
    
    async def register(self, request: RegisterRequest) -> UserResponse:
        """
        Endpoint pour l'inscription d'un nouvel utilisateur
        """
        try:
            # Appel du use case métier
            user = await self.auth_usecase.register_user(
                username=request.username,
                email=request.email,
                password=request.password
            )
            
            # Conversion vers le schéma de réponse
            return UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat()
            )
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur serveur lors de l'inscription: {str(e)}")
    
    async def login(self, request: LoginRequest) -> UserResponse:
        """
        Endpoint pour la connexion d'un utilisateur
        """
        try:
            # Appel du use case métier
            user = await self.auth_usecase.login_user(
                email=request.email,
                password=request.password
            )
            
            # Conversion vers le schéma de réponse
            return UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                is_active=True,  # Par défaut actif
                created_at=datetime.now().isoformat()  # On pourrait récupérer la vraie date depuis la BDD
            )
            
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))  # 401 pour authentification échouée
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur serveur lors de la connexion: {str(e)}") 