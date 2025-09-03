from tortoise.models import Model
from tortoise import fields
from enum import Enum

# =============================================================================
# ENUMS SIMPLES
# =============================================================================


class QuizSource(str, Enum):
    EXTERNAL_API = "external_api"  # quizapi.io
    CUSTOM = "custom"  # Vos quiz métiers


# =============================================================================
# GESTION UTILISATEUR
# =============================================================================


class User(Model):
    """Utilisateur candidat"""

    id = fields.IntField(pk=True)
    email = fields.CharField(max_length=255, unique=True)
    username = fields.CharField(max_length=100, unique=True)
    password_hash = fields.CharField(max_length=255)
    is_admin = fields.BooleanField(default=False)

    # Métadonnées
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    is_active = fields.BooleanField(default=True)

    class Meta:
        table = "users"


# =============================================================================
# TABLE OUTILS -
# =============================================================================


class Category(Model):
    """Categories"""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)  # "Linux", "Docker", etc.

    # Pour différencier nos catégories custom des externes
    source = fields.CharEnumField(QuizSource)
    external_id = fields.IntField(null=True)  # ID de l'API externe si applicable
    isTag = fields.BooleanField(default=False)  # Indique si c'est un tag personnalisé

    class Meta:
        table = "categories"


class Difficulty(Model):
    """Difficultés"""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)  # "Easy", "Medium", "Hard"
    xp_factor = fields.FloatField()

    class Meta:
        table = "difficulties"


# ---
class Level(Model):
    """Niveaux de xp"""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    min_xp = fields.IntField()
    max_xp = fields.IntField()

    class Meta:
        table = "levels"


class Badge(Model):
    """Badges"""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    description = fields.TextField()
    image_url = fields.CharField(max_length=255)


# =============================================================================
# PROGRESSION UTILISATEUR SIMPLE
# =============================================================================


class UserQuizAttempt(Model):
    """Tentatives de quiz par utilisateur"""

    id = fields.IntField(pk=True)
    user: fields.ForeignKeyRelation["User"] = fields.ForeignKeyField(
        "models.User", related_name="attempts"
    )

    # Quiz info
    category: fields.ForeignKeyRelation["Category"] = fields.ForeignKeyField(
        "models.Category", related_name="attempts"
    )
    difficulty: fields.ForeignKeyRelation["Difficulty"] = fields.ForeignKeyField(
        "models.Difficulty", related_name="attempts"
    )
    # Metadata
    correct_answers = fields.IntField(default=0)
    time_taken_seconds = fields.FloatField()
    xp_earned = fields.FloatField(default=0)
    attempted_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "user_quiz_attempts"


class UserStats(Model):
    """Stats par catégorie pour le dashboard"""

    id = fields.IntField(pk=True)
    user: fields.ForeignKeyRelation["User"] = fields.ForeignKeyField(
        "models.User", related_name="user_stats"
    )
    category: fields.ForeignKeyRelation["Category"] | None = fields.ForeignKeyField(
        "models.Category", related_name="user_stats", null=True
    )
    difficulty: fields.ForeignKeyRelation["Difficulty"] | None = fields.ForeignKeyField(
        "models.Difficulty", related_name="user_stats", null=True
    )

    # Stats basiques
    total_quizzes = fields.IntField(default=0)
    total_questions = fields.IntField(
        default=0
    )  # immaginons que les quizz n'ont pas tous les memes nb de questions
    total_correct_answers = fields.IntField(
        default=0
    )  # Pour le ratio  total_correct_answers / total_questions
    # ratio_correct_answers = fields.FloatField(default=0) -> sera calculé dans le domaine (metier pure de l'entité)
    # ---
    total_xp = fields.FloatField(default=0)
    level: fields.ForeignKeyRelation["Level"] = fields.ForeignKeyField(
        "models.Level", related_name="user_stats"
    )
    elo_rating = fields.FloatField(default=1500)
    # ---
    # average_time_taken = fields.FloatField(default=0) -> sera calculé dans le domaine (metier pure de l'entité)
    total_time_spent = fields.IntField(default=0)  # Pour le temps moyen de réponse
    # ---
    last_attempted_at = fields.DatetimeField(auto_now=True)
    # ---
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "user_stats"


class UserBadges(Model):
    user: fields.ForeignKeyRelation["User"] = fields.ForeignKeyField(
        "models.User", related_name="badges"
    )
    badge: fields.ForeignKeyRelation["Badge"] = fields.ForeignKeyField("models.Badge")
    achieved_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "user_badges"


# =============================================================================
# EXEMPLE NOUVELLE TABLE
# =============================================================================
