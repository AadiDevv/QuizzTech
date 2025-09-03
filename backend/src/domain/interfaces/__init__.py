# domain/interfaces/__init__.py
"""
Interfaces du domaine métier - Contrats des repositories

En Clean Architecture, les interfaces définissent les contrats métier
et sont placées dans le domaine pour respecter la règle de dépendance.
Les implémentations concrètes sont dans l'infrastructure.
"""

from .quiz_repository_interface import QuizRepositoryInterface
from .user_repository_interface import IUserRepository
from .type_repository_interface import ITypeRepository
from .level_repository_interface import ILevelRepository
from .user_stats_repository_interface import IUserStatsRepository
from .user_quiz_attempt_repository_interface import IUserQuizAttemptRepository

__all__ = [
    "QuizRepositoryInterface",
    "IUserRepository", 
    "ITypeRepository",
    "ILevelRepository",
    "IUserStatsRepository",
    "IUserQuizAttemptRepository",
]
