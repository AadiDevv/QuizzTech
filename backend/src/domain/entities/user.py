from dataclasses import dataclass

# TODO: Implémenter les entités métier quand nécessaire 

@dataclass
class User:
    id: int
    username: str
    email: str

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

@dataclass
class UserStats:
    id: int
    user: User
    category: Category
    difficulty: Difficulty
    total_quizzes: int
    total_questions: int
    total_correct_answers: int
    total_xp: float
    level: Level
    total_time_spent: int



