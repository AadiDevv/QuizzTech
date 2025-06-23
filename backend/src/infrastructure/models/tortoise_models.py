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

class Quiz(Model):
    """Questions - Structure calquée sur quizapi.io"""
    id = fields.IntField(pk=True)
    external_id = fields.IntField(null=True)  # ID de l'API externe
    
    # Structure exacte de l'API
    question = fields.TextField()
    description = fields.TextField(null=True)
    explanation = fields.TextField(null=True)
    tip = fields.TextField(null=True)
    
    # Relations
    category = fields.ForeignKeyField("models.Category", related_name="quizzes")
    difficulty = fields.CharEnumField(DifficultyLevel)
    source = fields.CharEnumField(QuizSource)
    
    # Métadonnées API
    multiple_correct_answers = fields.BooleanField(default=False)
    tags = fields.JSONField(null=True)  # Stockage direct du tableau de tags
    
    created_at = fields.DatetimeField(auto_now_add=True)
    
    class Meta:
        table = "quizzes"

class QuizAnswer(Model):
    """Réponses - Structure pour les 6 réponses de l'API"""
    id = fields.IntField(pk=True)
    quiz = fields.ForeignKeyField("models.Quiz", related_name="answers")
    
    # L'API retourne 6 réponses possibles
    answer_a = fields.TextField(null=True)
    answer_b = fields.TextField(null=True) 
    answer_c = fields.TextField(null=True)
    answer_d = fields.TextField(null=True)
    answer_e = fields.TextField(null=True)
    answer_f = fields.TextField(null=True)
    
    # Et 6 booléens pour les bonnes réponses
    correct_answer_a = fields.BooleanField(default=False)
    correct_answer_b = fields.BooleanField(default=False)
    correct_answer_c = fields.BooleanField(default=False)
    correct_answer_d = fields.BooleanField(default=False)
    correct_answer_e = fields.BooleanField(default=False)
    correct_answer_f = fields.BooleanField(default=False)
    
    class Meta:
        table = "quiz_answers"

# =============================================================================
# PROGRESSION UTILISATEUR SIMPLE
# =============================================================================

class UserQuizAttempt(Model):
    """Tentatives de quiz par utilisateur"""
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="attempts")
    quiz = fields.ForeignKeyField("models.Quiz", related_name="attempts")
    
    # Réponse simple
    selected_answers = fields.CharField(max_length=10)  # "a,c" ou "b" etc.
    is_correct = fields.BooleanField()
    time_taken_seconds = fields.IntField()
    xp_earned = fields.IntField(default=0)
    
    attempted_at = fields.DatetimeField(auto_now_add=True)
    
    class Meta:
        table = "user_quiz_attempts"

class UserCategoryStats(Model):
    """Stats par catégorie pour le dashboard"""
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="category_stats")
    category = fields.ForeignKeyField("models.Category", related_name="user_stats")
    
    # Stats basiques
    quizzes_attempted = fields.IntField(default=0)
    correct_answers = fields.IntField(default=0)
    total_xp = fields.IntField(default=0)
    
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "user_category_stats"
        unique_together = [("user", "category")]

# =============================================================================
# CACHE MOBILE SIMPLE
# =============================================================================

class OfflineQuizPack(Model):
    """Packs de quiz téléchargés pour hors-ligne"""
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="offline_packs")
    category = fields.ForeignKeyField("models.Category", related_name="offline_packs")
    
    quiz_data = fields.JSONField()  # JSON complet des quiz + réponses
    downloaded_at = fields.DatetimeField(auto_now_add=True)
    
    class Meta:
        table = "offline_quiz_packs"