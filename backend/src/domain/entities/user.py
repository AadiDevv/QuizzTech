from dataclasses import dataclass
from .types import Category, Difficulty, Level
# TODO: Implémenter les entités métier quand nécessaire 

@dataclass
class User:
    id: int
    username: str
    email: str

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

    def ratio_correct_answers(self) -> float:
        """Ratio de bonnes réponses sur le total de questions."""
        if self.total_questions == 0:
            return 0.0
        return (self.total_correct_answers / self.total_questions) * 100 # pourcentage

    def average_time_per_quiz(self) -> float:
        """Temps moyen passé par quiz."""
        if self.total_quizzes == 0:
            return 0.0
        return self.total_time_spent / self.total_quizzes

    def average_time_per_question(self) -> float:
        """Temps moyen passé par question."""
        if self.total_questions == 0:
            return 0.0
        return self.total_time_spent / self.total_questions



