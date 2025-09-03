from pydantic import BaseModel
from typing import Optional


class CategoryCreateDTO(BaseModel):
    name: str
    source: str
    external_id: Optional[int] = None


class CategoryGetDTO(BaseModel):
    user_id: int


class CategoryResponseDTO(BaseModel):
    id: int
    name: str
    source: str
    isTag: bool
    external_id: Optional[int]
    user_attemps_nb: Optional[int] = None

    class Config:
        orm_mode = True
        from_attributes = True


class DifficultyCreateDTO(BaseModel):
    name: str
    xp_factor: float


class DifficultyResponseDTO(BaseModel):
    id: int
    name: str
    xp_factor: float
    user_attemps_nb: Optional[int] = None

    class Config:
        orm_mode = True
        from_attributes = True
