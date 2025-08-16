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

    # Champs obligatoires d'abord
    user: User
    total_quizzes: int
    total_questions: int
    total_correct_answers: int
    total_xp: float
    level: Level
    total_time_spent: int
    elo_rating: float
    
    # Champs optionnels à la fin
    id: Optional[int] = None
    category: Optional[Category] = None
    difficulty: Optional[Difficulty] = None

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
            return 30.0
        elif self.total_quizzes <= 200:
            return 20.0
        else:
            return 15.0
    def difficulty_rating(self) -> float: # => Definition des points elo des difficultées en foncion de leur xp_factor 
        """
        Estime rating de la difficulté à partir de xp_factor
        
        1500 = rating de référence standard Elo (joueur moyen/neutre)
        
        Exemples de ratings calculés:
        • Facile (xp_factor = 0.8): 1500 + (0.8 - 1.0) * 200 = 1460 pts → plus accessible que neutre
        • Moyen (xp=1.3): 1500 + (1.3 - 1.0) * 200 = 1560 pts → niveau de référence standard
        • Difficile (xp=1.6): 1500 + (1.6 - 1.0) * 200 = 1620 pts → challenge pour experts
        
        Plus l'écart est grand, plus la probabilité de succès diminue exponentiellement
        """
        base = 1500.0  # Standard Elo de référence (joueur neutre)
        scale = 200.0  # Facteur d'amplification des différences
        xp_factor = self.difficulty.xp_factor if self.difficulty else 1.0
        return base + (xp_factor - 1.0) * scale

    def expected_score(self) -> float: # => Elelemnt central, caclul ELO
        """
        Calcule la probabilité de succès selon l'algorithme Elo standard
        
        Formule: 1 / (1 + 10^((rating_difficulté - rating_utilisateur) / 400))
        
        Exemples concrets:
        • Utilisateur 1500 vs Facile 1460: expected = 0.56 → 56% de chance de réussir
        • Utilisateur 1500 vs Moyen 1500: expected = 0.50 → 50% de chance (équilibré)
        • Utilisateur 1500 vs Difficile 1560: expected = 0.44 → 44% de chance de réussir
        
        Plus l'écart augmente, plus la probabilité diminue exponentiellement
        """
        diff_rating = self.difficulty_rating()
        return 1.0 / (1.0 + 10 ** ((diff_rating - self.elo_rating) / 400.0))


    # -----------------------
    def add_quiz_attempt(
        self, attempt: "UserQuizAttempt", total_questions_in_quiz: int
    ) -> "UserStats":
        """
        Ajoute les résultats d'un quiz attempt aux stats (logique métier)
        
        Args:
            attempt: L'essai de quiz à ajouter
            total_questions_in_quiz: Nombre total de questions du quiz
            use_auto_xp: Si True, recalcule automatiquement les XP selon la nouvelle logique
        """
        # Calcul rating Elo
        actual = attempt.correct_answers / attempt.total_questions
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


class UserQuizAttempt:
    """Entité pour les essais de quiz avec logique métier"""
    xp_per_question = 5

    def __init__(
        self,
        id: int,
        user: User,
        category: Category,
        difficulty: Difficulty,
        correct_answers: int,
        time_taken_seconds: float,
        attempted_at: datetime,
        xp_earned: Optional[float] = None  # Optionnel, sera calculé automatiquement
    ):
        self.id = id
        self.user = user
        self.category = category
        self.difficulty = difficulty
        self.correct_answers = correct_answers
        self.time_taken_seconds = time_taken_seconds
        self.attempted_at = attempted_at
        # Per default
        self.total_questions = 15
        self.expected_time_per_question = 20
        
        # Logique métier : calcul automatique des XP si non fourni
        self.calculate_xp_earned()  # Plus de paramètres
        

    def calculate_xp_earned(
        self,
    ) :
        """
        Calcule les XP gagnés de manière automatique et équitable
        
        Args:
            correct_answers: Nombre de bonnes réponses
            total_questions: Nombre total de questions du quiz
            time_taken_seconds: Temps pris pour le quiz
            difficulty_xp_factor: Facteur XP de la difficulté (1.0, 1.3, 1.6)
            expected_time_per_question: Temps attendu par question
            
        Returns:
            XP calculés automatiquement
        """
        if self.total_questions == 0:
            return 0
            
        # Base : 5 XP par bonne réponse
        base_xp = self.correct_answers * self.xp_per_question
        
        # Facteur de difficulté
        difficulty_bonus = base_xp * (self.difficulty.xp_factor - 1.0)
        
        # Bonus/Malus de performance
        success_rate = self.correct_answers / self.total_questions
        if success_rate >= 0.9:    # 90%+
            performance_multiplier = 1.3
        elif success_rate >= 0.8:  # 80-89%
            performance_multiplier = 1.1  
        elif success_rate >= 0.7:  # 70-79%
            performance_multiplier = 1.0
        elif success_rate >= 0.6:  # 60-69%
            performance_multiplier = 0.9
        else:                      # <60%
            performance_multiplier = 0.7
        
        # Bonus de rapidité (optionnel)
        expected_total_time = self.total_questions * self.expected_time_per_question
        if self.time_taken_seconds < expected_total_time * 0.7:  # 30% plus rapide
            speed_bonus = 1.2
        elif self.time_taken_seconds < expected_total_time:      # Dans les temps
            speed_bonus = 1.0
        else:                                               # Trop lent
            speed_bonus = 0.9
        
        # Calcul final
        final_xp = (base_xp + difficulty_bonus) * performance_multiplier * speed_bonus
        self.xp_earned = max(1, int(final_xp))  # Minimum 1 XP
        return self.xp_earned

    
