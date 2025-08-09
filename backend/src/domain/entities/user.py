from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from .types import Category, Difficulty, Level


@dataclass
class User:
    """Entité User avec logique métier d'authentification"""
    id: int
    username: str
    email: str
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_admin: Optional[bool]=False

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
        return {"sub": str(self.id), "email": self.email, "username": self.username, "is_admin": self.is_admin or False}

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
    category: Optional[Category]
    difficulty: Optional[Difficulty]
    total_quizzes: int
    total_questions: int
    total_correct_answers: int
    total_xp: float
    level: Level
    total_time_spent: int
    elo_rating: float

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

    # -----------------------
    def K_factor(self) -> float: # => Range de gain de point plus grand pour les nouveau
        if self.total_quizzes <= 30:
            return 40.0
        elif self.total_quizzes <= 200:
            return 20.0
        else:
            return 10.0
    def difficulty_rating(self) -> float: # => Definition des points elo des difficultées en foncion de leur xp_factor 
        """Estime rating de la difficulté à partir de xp_factor"""
        base = 1500.0
        scale = 200.0
        xp_factor = self.difficulty.xp_factor if self.difficulty else 1.0
        return base + (xp_factor - 1.0) * scale

    def expected_score(self) -> float: # => Elelemnt central, caclul ELO
        diff_rating = self.difficulty_rating()
        return 1.0 / (1.0 + 10 ** ((diff_rating - self.elo_rating) / 400.0))


    # -----------------------
    def add_quiz_attempt(
        self, attempt: "UserQuizAttempt", total_questions_in_quiz: int
    ) -> "UserStats":
        """Ajoute les résultats d'un quiz attempt aux stats (logique métier)"""
         # Calcul rating Elo
        actual = attempt.correct_answers / total_questions_in_quiz if total_questions_in_quiz else 0.0
        expected = self.expected_score()
        K = self.K_factor()
        new_rating = self.elo_rating + K * (actual - expected)

        # Incrémenter les compteurs
        new_total_quizzes = self.total_quizzes + 1
        new_total_questions = self.total_questions + total_questions_in_quiz
        new_total_correct_answers = self.total_correct_answers + attempt.correct_answers
        new_total_xp = self.total_xp + attempt.xp_earned
        new_total_time_spent = self.total_time_spent + int(attempt.time_taken_seconds)

        # Créer une nouvelle instance avec les stats mises à jour
        return UserStats(
            id=self.id,
            user=self.user,
            category=self.category,
            difficulty=self.difficulty,
            total_quizzes=new_total_quizzes,
            total_questions=new_total_questions,
            total_correct_answers=new_total_correct_answers,
            total_xp=new_total_xp,
            level=self.level,  # Le niveau sera recalculé dans le use case
            total_time_spent=new_total_time_spent,
            elo_rating=new_rating
        )

    @staticmethod
    def create_new_stats(
        user: User,
        category: Optional[Category],
        difficulty: Optional[Difficulty],
        level: Level,
        attempt: "UserQuizAttempt",
        total_questions_in_quiz: int,
    ) -> "UserStats":
        """Crée de nouvelles stats à partir d'un premier attempt (logique métier)"""
        return UserStats(
            id=0,  # Sera généré par la DB
            user=user,
            category=category or None,
            difficulty=difficulty or None,
            total_quizzes=1,
            total_questions=total_questions_in_quiz,
            total_correct_answers=attempt.correct_answers,
            total_xp=attempt.xp_earned,
            level=level,
            total_time_spent=int(attempt.time_taken_seconds),
            elo_rating=1500
        )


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
    time_taken_seconds: float
    xp_earned: float
    attempted_at: datetime
