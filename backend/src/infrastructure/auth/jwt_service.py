from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()

class JWTService:
    """Service pour la gestion des tokens JWT"""
    
    def __init__(self):
        # Configuration JWT
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.algorithm = "HS256"
        self.access_token_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))
        
        # Configuration du hachage de mots de passe
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Génère un token JWT d'accès
        """
        to_encode = data.copy()
        
        # Définir l'expiration
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        # Ajouter les claims
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        })
        
        # Encoder le token
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """
        Vérifie et décode un token JWT
        Retourne le payload si valide, None sinon
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Vérifier le type de token
            if payload.get("type") != "access":
                return None
                
            # Vérifier l'expiration (automatique avec jose)
            return payload
            
        except JWTError:
            return None
    
    def get_user_from_token(self, token: str) -> Optional[dict]:
        """
        Extrait les informations utilisateur d'un token
        """
        payload = self.verify_token(token)
        if not payload:
            return None
            
        user_id = payload.get("sub")
        if user_id is None:
            return None
            
        return {
            "user_id": int(user_id),
            "email": payload.get("email"),
            "username": payload.get("username")
        }
    
    def hash_password(self, password: str) -> str:
        """Hache un mot de passe"""
        return self.pwd_context.hash(password)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Vérifie un mot de passe contre son hash"""
        return self.pwd_context.verify(plain_password, hashed_password) 