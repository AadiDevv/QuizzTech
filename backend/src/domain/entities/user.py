from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from .types import Category, Difficulty, Level


@dataclass
class User:
    """Entité User avec logique métier d'authentification"""

    username: str
    email: str
    id: Optional[int] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def is_valid_email(self) -> bool:
        """Vérifie si l'email a un format valide (logique métier)"""
        return "@" in self.email and "." in self.email.split("@")[1]

    def is_username_valid(self) -> bool:
        """Vérifie si le username respecte les règles métier"""
        return len(self.username) >= 3 and self.username.replace("_", "").isalnum()

    def can_authenticate(self) -> bool:
        """Vérifie si l'utilisateur peut s'authentifier"""
        return self.is_active and self.is_valid_email() and self.is_username_valid()

    def get_display_name(self) -> str:
        """Retourne le nom d'affichage formaté"""
        return self.username.capitalize()

    def to_jwt_payload(self) -> dict:
        """Génère le payload JWT pour cet utilisateur (logique métier)"""
        return {"sub": str(self.id), "email": self.email, "username": self.username}

    @staticmethod
    def validate_password(password: str) -> bool:
        """Valide un mot de passe selon les règles métier"""
        return len(password) >= 6

    @staticmethod
    def validate_username(username: str) -> bool:
        """Valide un nom d'utilisateur selon les règles métier"""
        return len(username) >= 3 and username.replace("_", "").isalnum()


@dataclass
class UserStats:
    """Entité pour les statistiques détaillées par catégorie/difficulté"""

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
        return (self.total_correct_answers / self.total_questions) * 100  # pourcentage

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

    def performance_rating(self) -> str:
        """Évalue la performance de l'utilisateur"""
        success_rate = self.ratio_correct_answers()
        if success_rate >= 90:
            return "Excellent"
        elif success_rate >= 70:
            return "Bon"
        elif success_rate >= 50:
            return "Moyen"
        else:
            return "À améliorer"


@dataclass
class UserQuizAttempt:
    """Entité pour les essais de quiz"""

    id: int
    user: User

    # Quiz info
    category: Category
    difficulty: Difficulty
    # Metadata
    correct_answers: int
    time_taken_seconds: int
    xp_earned: float
    attempted_at: datetime
