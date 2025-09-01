from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:
    id: int
    name: str
    source: str
    isTag: bool
    external_id: Optional[int]
    user_attemps_nb: Optional[int] = None


@dataclass
class Difficulty:
    id: int
    name: str
    xp_factor: float
    user_attemps_nb: Optional[int] = None


@dataclass
class Level:
    id: int | None
    name: str
    min_xp: int
    max_xp: int
