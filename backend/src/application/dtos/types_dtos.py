from pydantic import BaseModel
from typing import Optional

class CategoryCreateDTO(BaseModel):
    name: str
    source: str
    external_id: Optional[int] = None
    
class DifficultyCreateDTO(BaseModel):
    name: str
    xp_factor: float