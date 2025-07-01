from dataclasses import dataclass

@dataclass
class Category:
    id: int | None 
    name: str

@dataclass
class Difficulty:
    id: int | None 
    name: str
    xp_factor: float

@dataclass
class Level:
    id: int | None 
    name: str
    min_xp: int
    max_xp: int

