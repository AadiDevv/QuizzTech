from dataclasses import dataclass
from typing import Optional

@dataclass
class Category:
    id: Optional[int] 
    name: str
    source: str
    external_id: Optional[int]

@dataclass
class Difficulty:
    id: Optional[int] 
    name: str
    xp_factor: float

@dataclass
class Level:
    id: int | None 
    name: str
    min_xp: int
    max_xp: int

