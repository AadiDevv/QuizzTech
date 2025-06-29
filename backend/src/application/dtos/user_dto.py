from pydantic import BaseModel, EmailStr

class UserCreateDTO(BaseModel):
    username: str
    email: EmailStr
    password: str  # Mot de passe en clair, à hasher avant stockage

class UserReadDTO(BaseModel):
    id: int
    username: str
    email: EmailStr 