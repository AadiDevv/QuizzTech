import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from application.dtos.userQuizAttempt_dots import (
    UserQuizAttemptCreateDTO,
    UserQuizAttemptResponseDTO,
)
from application.usecases.userAttempt_usecase import UserAttemptUseCase


class DummyObj:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


@pytest.mark.asyncio
async def test_create_user_attempt_success():
    # Arrange
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    dto = UserQuizAttemptCreateDTO(
        user_id=1,
        category_id=10,
        difficulty_id=2,
        correct_answers=12,
        time_taken_seconds=100,
        attempted_at=None,
    )

    user = DummyObj(id=1)
    category = DummyObj(id=10)
    difficulty = DummyObj(id=2, xp_factor=1.5)

    user_repo.find_by_id.return_value = user
    type_repo.cat_find_by_id.return_value = category
    type_repo.diff_find_by_id.return_value = difficulty

    saved_attempt = DummyObj(
        id=99,
        user=user,
        category=category,
        difficulty=difficulty,
        correct_answers=dto.correct_answers,
        time_taken_seconds=dto.time_taken_seconds,
        xp_earned=150,
        attempted_at=datetime.now(),
    )

    quiz_attempt_repo.create_user_quiz_attempt.return_value = saved_attempt
    user_stats_usecase.update_all_user_stats.return_value = None

    # Act
    result = await usecase.create_user_attempt(dto)

    # Assert
    assert isinstance(result, UserQuizAttemptResponseDTO)
    assert result.id == 99
    assert result.user_id == 1
    assert result.category_id == 10
    assert result.difficulty_id == 2
    assert result.correct_answers == 12
    quiz_attempt_repo.create_user_quiz_attempt.assert_awaited_once()
    user_stats_usecase.update_all_user_stats.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_user_attempt_uses_attempted_at_if_provided():
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    attempted_at = datetime(2023, 1, 1)
    dto = UserQuizAttemptCreateDTO(
        user_id=1,
        category_id=10,
        difficulty_id=2,
        correct_answers=5,
        time_taken_seconds=80,
        attempted_at=attempted_at,
    )

    user = DummyObj(id=1)
    category = DummyObj(id=10)
    difficulty = DummyObj(id=2, xp_factor=1.2)

    user_repo.find_by_id.return_value = user
    type_repo.cat_find_by_id.return_value = category
    type_repo.diff_find_by_id.return_value = difficulty

    saved_attempt = DummyObj(
        id=42,
        user=user,
        category=category,
        difficulty=difficulty,
        correct_answers=5,
        time_taken_seconds=80,
        xp_earned=60,
        attempted_at=attempted_at,
    )

    quiz_attempt_repo.create_user_quiz_attempt.return_value = saved_attempt
    user_stats_usecase.update_all_user_stats.return_value = None

    result = await usecase.create_user_attempt(dto)

    assert result.attempted_at == attempted_at


@pytest.mark.asyncio
async def test_create_user_attempt_fails_when_saved_ids_missing():
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    dto = UserQuizAttemptCreateDTO(
        user_id=1,
        category_id=10,
        difficulty_id=2,
        correct_answers=10,
        time_taken_seconds=90,
    )

    user = DummyObj(id=1)
    category = DummyObj(id=10)
    difficulty = DummyObj(id=2, xp_factor=2.0)

    user_repo.find_by_id.return_value = user
    type_repo.cat_find_by_id.return_value = category
    type_repo.diff_find_by_id.return_value = difficulty

    saved_attempt = DummyObj(
        id=101,
        user=DummyObj(id=None),  # Missing ID
        category=category,
        difficulty=difficulty,
        correct_answers=10,
        time_taken_seconds=90,
        xp_earned=200,
        attempted_at=datetime.now(),
    )

    quiz_attempt_repo.create_user_quiz_attempt.return_value = saved_attempt
    user_stats_usecase.update_all_user_stats.return_value = None

    with pytest.raises(
        ValueError, match="Les IDs user, category et difficulty sont requis"
    ):
        await usecase.create_user_attempt(dto)


@pytest.mark.asyncio
async def test_create_user_attempt_propagates_total_questions():
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    dto = UserQuizAttemptCreateDTO(
        user_id=1,
        category_id=10,
        difficulty_id=2,
        correct_answers=8,
        time_taken_seconds=70,
    )

    user_repo.find_by_id.return_value = DummyObj(id=1)
    type_repo.cat_find_by_id.return_value = DummyObj(id=10)
    type_repo.diff_find_by_id.return_value = DummyObj(id=2, xp_factor=1.0)

    quiz_attempt_repo.create_user_quiz_attempt.return_value = DummyObj(
        id=77,
        user=DummyObj(id=1),
        category=DummyObj(id=10),
        difficulty=DummyObj(id=2, xp_factor=1.0),
        correct_answers=8,
        time_taken_seconds=70,
        xp_earned=80,
        attempted_at=datetime.now(),
    )

    await usecase.create_user_attempt(dto, total_questions_in_quiz=25)

    # Vérifier que le 2e argument est bien 25
    args, _ = user_stats_usecase.update_all_user_stats.await_args
    assert args[1] == 25


@pytest.mark.asyncio
async def test_get_user_attempts_returns_list():
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    attempts = [
        DummyObj(
            id=1,
            user=DummyObj(id=1),
            category=DummyObj(id=10),
            difficulty=DummyObj(id=2, xp_factor=1.0),
            correct_answers=7,
            time_taken_seconds=50,
            xp_earned=70,
            attempted_at=datetime.now(),
        )
    ]
    quiz_attempt_repo.find.return_value = attempts

    result = await usecase.get_user_attempts(user_id=1)

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0].id == 1


@pytest.mark.asyncio
async def test_get_user_attempts_with_filters():
    quiz_attempt_repo = AsyncMock()
    user_stats_repo = AsyncMock()
    user_repo = AsyncMock()
    type_repo = AsyncMock()
    level_repo = AsyncMock()
    user_stats_usecase = AsyncMock()

    usecase = UserAttemptUseCase(
        quiz_attempt_repo,
        user_stats_repo,
        user_repo,
        type_repo,
        level_repo,
        user_stats_usecase,
    )

    quiz_attempt_repo.find.return_value = []

    await usecase.get_user_attempts(user_id=1, category_id=10, difficulty_id=2)

    quiz_attempt_repo.find.assert_awaited_with(
        user_id=1, category_id=10, difficulty_id=2
    )


@pytest.mark.asyncio
async def test_create_user_attempt_raises_if_user_or_category_or_difficulty_missing():
    # Arrange
    dummy_repo = type("DummyRepo", (), {})()
    dummy_repo.find = lambda **kwargs: []
    dummy_repo.create_user_quiz_attempt = lambda obj: obj  # Pas utilisé ici

    # Repos mockés
    class FakeUserRepo:
        async def find_by_id(self, user_id):
            return None  # Simule user introuvable

    class FakeTypeRepo:
        async def cat_find_by_id(self, category_id):
            return object()

        async def diff_find_by_id(self, difficulty_id):
            return object()

    # UseCase avec user manquant
    usecase = UserAttemptUseCase(
        quiz_attempt_repo=dummy_repo,
        user_stats_repo=dummy_repo,
        user_repo=FakeUserRepo(),
        type_repo=FakeTypeRepo(),
        level_repo=dummy_repo,
        user_stats_usecase=dummy_repo,
    )

    dto = UserQuizAttemptCreateDTO(
        user_id=999,
        category_id=1,
        difficulty_id=1,
        correct_answers=10,
        time_taken_seconds=120,
        attempted_at=datetime.now(),
    )

    # Act & Assert
    with pytest.raises(ValueError) as exc_info:
        await usecase.create_user_attempt(dto)

    assert "Utilisateur" in str(exc_info.value)
