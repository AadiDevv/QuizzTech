from dataclasses import dataclass

@dataclass
class Category:
    id: int
    name: str

@dataclass
class Difficulty:
    id: int
    name: str
    xp_factor: float

@dataclass
class Level:
    id: int
    name: str
    min_xp: int
    max_xp: int

