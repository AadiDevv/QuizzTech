"""
Fixtures partagées pour tous les tests
Évite la duplication de code (DRY principle)
"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from domain.entities.user import User, UserQuizAttempt, UserStats
from application.dtos.user_dtos import UserCreateDTO, UserLoginDTO
from application.dtos.userQuizAttempt_dots import UserQuizAttemptCreateDTO


@pytest.fixture
def mock_user():
    """Utilisateur de test standard"""
    return User(
        id=1,
        username="testuser",
        email="test@example.com"
    )


@pytest.fixture
def mock_user_dto():
    """DTO de création d'utilisateur standard"""
    return UserCreateDTO(
        username="newuser",
        email="new@example.com",
        password="securepass123"
    )


@pytest.fixture
def mock_login_dto():
    """DTO de connexion standard"""
    return UserLoginDTO(
        email="test@example.com",
        password="password123"
    )


@pytest.fixture
def mock_user_repository():
    """Repository utilisateur mocké"""
    repo = AsyncMock()
    repo.find_by_email = AsyncMock(return_value=None)
    repo.find_by_username = AsyncMock(return_value=None)
    repo.find_by_id = AsyncMock(return_value=User(id=1, username="test", email="test@example.com"))
    repo.create_user = AsyncMock(return_value=User(id=1, username="test", email="test@example.com"))
    return repo


@pytest.fixture
def mock_jwt_service():
    """Service JWT mocké"""
    service = MagicMock()
    service.hash_password = MagicMock(return_value="hashed_password")
    service.verify_password = MagicMock(return_value=True)
    service.create_access_token = MagicMock(return_value="fake.jwt.token")
    service.verify_token = MagicMock(return_value={"user_id": 1, "username": "test"})
    return service


@pytest.fixture
def mock_email_validator():
    """Validateur d'email mocké"""
    validator = MagicMock()
    validator.validate = MagicMock(return_value=MagicMock(
        is_valid=True,
        normalized_email="test@example.com",
        errors=[],
        warnings=[]
    ))
    return validator


@pytest.fixture
def mock_quiz_attempt_dto():
    """DTO de tentative de quiz standard"""
    return UserQuizAttemptCreateDTO(
        user_id=1,
        category_id=10,
        difficulty_id=2,
        correct_answers=8,
        time_taken_seconds=120,
        attempted_at=datetime.now()
    )


@pytest.fixture
def mock_quiz_attempt():
    """Tentative de quiz standard"""
    return UserQuizAttempt(
        id=1,
        user=User(id=1, username="test", email="test@example.com"),
        category=MagicMock(id=10),
        difficulty=MagicMock(id=2, xp_factor=1.0),
        correct_answers=8,
        time_taken_seconds=120,
        xp_earned=80,
        attempted_at=datetime.now()
    )


@pytest.fixture
def mock_user_stats():
    """Statistiques utilisateur standard"""
    return UserStats(
        id=1,
        user=User(id=1, username="test", email="test@example.com"),
        category=MagicMock(id=10),
        difficulty=MagicMock(id=2),
        total_attempts=5,
        correct_answers=40,
        total_xp=200,
        level=MagicMock(name="Beginner")
    )


@pytest.fixture
def mock_repositories():
    """Tous les repositories mockés"""
    return {
        "user_repo": mock_user_repository(),
        "quiz_attempt_repo": AsyncMock(),
        "user_stats_repo": AsyncMock(),
        "type_repo": AsyncMock(),
        "level_repo": AsyncMock(),
    }
