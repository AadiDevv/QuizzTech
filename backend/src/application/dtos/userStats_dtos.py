from typing import TypedDict
from pydantic import BaseModel


class UserStatsFilter(TypedDict, total=False):
    category_id: int
    difficulty_id: int
    level_id: int

# class UserStatsResponseDTO(BaseModel):
#     id: int
#     user: 
