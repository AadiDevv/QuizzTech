from pydantic import BaseModel, EmailStr
from typing import Optional

# =============================================================================
# DTOs pour la communication entre couches
# =============================================================================


class SubmitAnswerRequest(BaseModel):
    question_id: int
    user_answer: str


class UserCreateDTO(BaseModel):
    username: str
    email: EmailStr
    password: str  # Mot de passe en clair, à hasher avant stockage

    class Config:
        json_schema_extra = {
            "example": {
                "username": "toto",
                "email": "john@gmail.com",
                "password": "123456789",
            }
        }


class UserLoginDTO(BaseModel):
    email: EmailStr
    password: str

    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@gmail.com",
                "password": "123456789",
            }
        }


class UserReadDTO(BaseModel):
    id: Optional[int]
    username: str
    email: EmailStr
    is_active: bool = True
    created_at: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "username": "johndoe",
                "email": "john@gmail.com",
                "is_active": True,
                "created_at": "2024-01-15T10:30:00",
            }
        }


# =============================================================================
# Schemas pour les requêtes/réponses HTTP (FastAPI)
# =============================================================================


class TokenResponse(BaseModel):
    """Schéma de réponse avec token JWT"""

    access_token: str
    token_type: str
    expires_in: int  # en secondes
    user: UserReadDTO

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
                "user": {
                    "id": 1,
                    "username": "johndoe",
                    "email": "john@example.com",
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00",
                },
            }
        }


class UserFromToken(BaseModel):
    """Schéma pour l'utilisateur extrait d'un token"""

    user_id: int
    email: str
    username: str
