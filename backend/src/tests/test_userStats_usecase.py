# src/tests/test_userStats_usecase.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from application.usecases.userStats_usecase import UserStatsUseCase
from domain.entities.user import UserQuizAttempt, UserStats


# ----------------------------
# Fixtures
# ----------------------------
@pytest.fixture
def mock_user_stats_repo():
    repo = AsyncMock()
    repo.get_all_user_stats = AsyncMock(return_value=[])
    repo.bulk_upsert_user_stats = AsyncMock()
    repo.get_user_stats = AsyncMock()
    repo.get_stats_for_all_users = AsyncMock()
    repo.delete_user_stats = AsyncMock(
        return_value=MagicMock(success=True, message="ok", deleted_count=1)
    )
    return repo


@pytest.fixture
def mock_level_repo():
    repo = AsyncMock()
    default_level = MagicMock()
    default_level.name = "Beginner"
    repo.get_default_level = AsyncMock(return_value=default_level)
    repo.get_level_by_xp = AsyncMock(return_value=default_level)
    return repo


@pytest.fixture
def usecase(mock_user_stats_repo, mock_level_repo):
    return UserStatsUseCase(mock_user_stats_repo, mock_level_repo)


# ----------------------------
# Tests
# ----------------------------


@pytest.mark.asyncio
async def test_update_all_user_stats_creates_new_stats(usecase, mock_user_stats_repo):
    user = MagicMock(id=42)
    category = MagicMock(id=5)
    difficulty = MagicMock(id=2, xp_factor=1.0)

    attempt = UserQuizAttempt(
        id=1,
        user=user,
        category=category,
        difficulty=difficulty,
        correct_answers=10,
        time_taken_seconds=60,
        xp_earned=10,
        attempted_at=datetime.now(),
    )

    mock_stat = MagicMock(spec=UserStats)
    mock_stat.total_xp = 10
    mock_stat.level = MagicMock()
    mock_stat.add_quiz_attempt = MagicMock(return_value=mock_stat)

    # Patch create_new_stats pour retourner notre mock_stat
    with patch(
        "application.usecases.userStats_usecase.UserStats.create_new_stats",
        return_value=mock_stat,
    ):
        await usecase.update_all_user_stats(attempt, total_questions_in_quiz=20)

    # Vérifier que bulk_upsert a bien été appelé
    assert mock_user_stats_repo.bulk_upsert_user_stats.await_count == 1


@pytest.mark.asyncio
async def test_update_all_user_stats_updates_existing_stat(usecase):
    # Arrange
    attempt = UserQuizAttempt(
        id=1,
        user=MagicMock(id=42),
        category=MagicMock(id=5),
        difficulty=MagicMock(id=2, xp_factor=1.0),
        correct_answers=10,
        time_taken_seconds=60,
        xp_earned=10,
        attempted_at=datetime.now(),
    )

    existing_stat = MagicMock()
    existing_stat.category = attempt.category
    existing_stat.difficulty = attempt.difficulty
    existing_stat.add_quiz_attempt = MagicMock(return_value=existing_stat)

    # Patch get_all_user_stats et bulk_upsert_user_stats
    usecase.user_stats_repo.get_all_user_stats = AsyncMock(return_value=[existing_stat])
    usecase.user_stats_repo.bulk_upsert_user_stats = AsyncMock(return_value=None)

    # Act
    await usecase.update_all_user_stats(attempt, total_questions_in_quiz=20)

    # Assert: vérifier que bulk_upsert a été appelé avec les bons arguments
    usecase.user_stats_repo.bulk_upsert_user_stats.assert_awaited_once()


@pytest.mark.asyncio
async def test_prepare_single_stat_creates_stat(usecase):
    attempt = UserQuizAttempt(
        id=1,
        user=MagicMock(id=42),
        category=MagicMock(id=5),
        difficulty=MagicMock(id=2, xp_factor=1.0),
        correct_answers=10,
        time_taken_seconds=60,
        xp_earned=10,
        attempted_at=datetime.now(),
    )

    mock_stat = MagicMock()
    mock_stat.total_xp = 10
    mock_stat.total_attempts = 1
    mock_stat.add_quiz_attempt = MagicMock(return_value=mock_stat)

    with patch(
        "application.usecases.userStats_usecase.UserStats.create_new_stats",
        return_value=mock_stat,
    ):
        result = await usecase._prepare_single_stat(
            attempt=attempt,
            total_questions_in_quiz=20,
            category_id=attempt.category.id,
            difficulty_id=attempt.difficulty.id,
            existing_stats=[],
        )

    assert result["is_created"] is True
    assert result["stat"] == mock_stat


@pytest.mark.asyncio
async def test_prepare_single_stat_updates_existing_stat(usecase):
    attempt = UserQuizAttempt(
        id=1,
        user=MagicMock(id=42),
        category=MagicMock(id=5),
        difficulty=MagicMock(id=2, xp_factor=1.0),
        correct_answers=10,
        time_taken_seconds=60,
        xp_earned=10,
        attempted_at=datetime.now(),
    )

    existing_stat = MagicMock()
    existing_stat.category = attempt.category
    existing_stat.difficulty = attempt.difficulty
    existing_stat.add_quiz_attempt = MagicMock(return_value=existing_stat)

    result = await usecase._prepare_single_stat(
        attempt=attempt,
        total_questions_in_quiz=20,
        category_id=attempt.category.id,
        difficulty_id=attempt.difficulty.id,
        existing_stats=[existing_stat],
    )

    assert result["is_created"] is False
    assert result["stat"] == existing_stat


@pytest.mark.asyncio
async def test_delete_user_stats(usecase, mock_user_stats_repo):
    result = await usecase.delete_user_stats(42, category_id=5)
    assert result["success"] is True
    assert result["deleted_count"] == 1
