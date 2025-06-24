from tortoise.models import Model
from tortoise import fields
from enum import Enum

# =============================================================================
# ENUMS SIMPLES
# =============================================================================

class QuizSource(str, Enum):
    EXTERNAL_API = "external_api"  # quizapi.io
    CUSTOM = "custom"              # Vos quiz métiers

class DifficultyLevel(str, Enum):
    Easy = "Easy"
    Medium = "Medium" 
    Hard = "Hard"

# =============================================================================
# GESTION UTILISATEUR
# =============================================================================

class User(Model):
    """Utilisateur candidat"""
    id = fields.IntField(pk=True)
    email = fields.CharField(max_length=255, unique=True)
    username = fields.CharField(max_length=100, unique=True)
    password_hash = fields.CharField(max_length=255)
    
    # Gamification basique
    total_xp = fields.IntField(default=0)
    level = fields.IntField(default=1)
    
    # Métadonnées
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    is_active = fields.BooleanField(default=True)

    class Meta:
        table = "users"

# =============================================================================
# STRUCTURE QUIZ - COLLE À L'API EXTERNE
# =============================================================================

class Category(Model):
    """Categories - Structure identique à quizapi.io"""
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)  # "Linux", "Docker", etc.
    
    # Pour différencier nos catégories custom des externes
    source = fields.CharEnumField(QuizSource)  
    external_id = fields.IntField(null=True)  # ID de l'API externe si applicable
    
    class Meta:
        table = "categories"


# =============================================================================
# PROGRESSION UTILISATEUR SIMPLE
# =============================================================================

class UserQuizAttempt(Model):
    """Tentatives de quiz par utilisateur"""
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="attempts")
    
    # Quiz info
    category = fields.ForeignKeyField("models.Category", related_name="attempts")
    difficulty = fields.CharEnumField(DifficultyLevel)

    # Metadata
    correct_answers = fields.IntField(default=0)
    time_taken_seconds = fields.IntField()
    xp_earned = fields.IntField(default=0)
    attempted_at = fields.DatetimeField(auto_now_add=True)
    
    class Meta:
        table = "user_quiz_attempts"

class UserStats(Model):
    """Stats par catégorie pour le dashboard"""
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="category_stats")
    category = fields.ForeignKeyField("models.Category", related_name="user_stats")
    difficulty = fields.CharEnumField(DifficultyLevel)
    
    # Stats basiques
    quizzes_achieved = fields.IntField(default=0)
    good_answers_ratio = fields.IntField(default=0)
    total_xp = fields.IntField(default=0)
    total_time_spent = fields.IntField(default=0)
    
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "user_category_stats"
        unique_together = [("user", "category")]

class UserBestScores(Model):
    user = fields.ForeignKeyField("models.User", related_name="best_scores")
    category = fields.ForeignKeyField("models.Category")
    difficulty = fields.CharEnumField(DifficultyLevel)
    
    correct_answers = fields.IntField()
    time_taken = fields.IntField()  # en secondes
    achieved_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "user_best_scores"
        unique_together = [("user", "category", "difficulty")]

# =============================================================================
# EXEMPLE NOUVELLE TABLE
# =============================================================================

