from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from infrastructure.auth.jwt_service import JWTService
from presentation.schemas.request_models import UserFromToken

# Schéma de sécurité Bearer
security = HTTPBearer()
optional_security = HTTPBearer(auto_error=False)  # Pour l'auth optionnelle

class AuthMiddleware:
    """Middleware pour l'authentification JWT"""
    
    def __init__(self, jwt_service: JWTService):
        self.jwt_service = jwt_service
    
    def get_current_user(self, credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserFromToken:
        """
        Dépendance FastAPI pour récupérer l'utilisateur actuel depuis le token JWT
        Utilisable avec Depends() dans les routes protégées
        """
        token = credentials.credentials
        
        # Vérifier le token
        user_data = self.jwt_service.get_user_from_token(token)
        
        if user_data is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token invalide ou expiré",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return UserFromToken(**user_data)
    
    def get_current_user_optional(self, credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security)) -> Optional[UserFromToken]:
        """
        Dépendance FastAPI pour récupérer l'utilisateur actuel (optionnel)
        Retourne None si pas de token ou token invalide
        """
        if not credentials:
            return None
            
        token = credentials.credentials
        user_data = self.jwt_service.get_user_from_token(token)
        
        if user_data is None:
            return None
            
        return UserFromToken(**user_data)

# Fonction utilitaire pour créer les dépendances
def create_auth_dependency(jwt_service: JWTService):
    """
    Factory pour créer les dépendances d'authentification
    """
    auth_middleware = AuthMiddleware(jwt_service)
    
    def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserFromToken:
        return auth_middleware.get_current_user(credentials)
    
    def get_current_user_optional(credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security)) -> Optional[UserFromToken]:
        return auth_middleware.get_current_user_optional(credentials)
    
    return get_current_user, get_current_user_optional 