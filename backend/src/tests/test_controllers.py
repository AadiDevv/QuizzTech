"""
Tests des contrôleurs (Presentation Layer)
Points d'entrée de l'API
"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from presentation.controllers.auth_controller import AuthController
from presentation.controllers.user_stats_controller import UserStatsController
from presentation.controllers.type_controller import TypeController
from application.dtos.user_dtos import UserCreateDTO, UserLoginDTO
from application.dtos.userStats_dtos import UserStatsResponseDTO


@pytest.mark.unit
class TestAuthController:
    """Tests du contrôleur d'authentification"""

    @pytest.fixture
    def mock_auth_usecase(self):
        """Use case d'authentification mocké"""
        usecase = AsyncMock()
        usecase.register_user = AsyncMock()
        usecase.login_user = AsyncMock()
        usecase.update_user_profile = AsyncMock()
        usecase.delete_user = AsyncMock()
        return usecase

    @pytest.fixture
    def auth_controller(self, mock_auth_usecase):
        """Contrôleur d'authentification avec mocks"""
        return AuthController(auth_usecase=mock_auth_usecase)

    @pytest.mark.asyncio
    async def test_register_user_success(self, auth_controller, mock_auth_usecase):
        """Test d'inscription réussie"""
        # Arrange
        from application.dtos.user_dtos import UserCreateDTO
        user_data = UserCreateDTO(
            username="testuser",
            email="test@example.com",
            password="securepass123"
        )
        mock_user = MagicMock(id=1, username="testuser", email="test@example.com", is_admin=False)
        mock_auth_usecase.register_user.return_value = (mock_user, "fake.jwt.token")

        # Act
        result = await auth_controller.register(user_data)

        # Assert
        assert result.user.username == "testuser"
        assert result.access_token == "fake.jwt.token"
        mock_auth_usecase.register_user.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_register_user_validation_error(self, auth_controller, mock_auth_usecase):
        """Test d'inscription avec erreur de validation"""
        # Arrange
        from application.dtos.user_dtos import UserCreateDTO
        user_data = UserCreateDTO(
            username="t",  # Trop court
            email="test@example.com",  # Email valide
            password="123"  # Trop court
        )
        mock_auth_usecase.register_user.side_effect = ValueError("Validation error")

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await auth_controller.register(user_data)
        
        assert exc_info.value.status_code == 400

    @pytest.mark.asyncio
    async def test_login_user_success(self, auth_controller, mock_auth_usecase):
        """Test de connexion réussie"""
        # Arrange
        from application.dtos.user_dtos import UserLoginDTO
        login_data = UserLoginDTO(
            email="test@example.com",
            password="password123"
        )
        mock_user = MagicMock(id=1, username="testuser", email="test@example.com", is_admin=False)
        mock_auth_usecase.login_user.return_value = (mock_user, "fake.jwt.token")

        # Act
        result = await auth_controller.login(login_data)

        # Assert
        assert result.user.username == "testuser"
        assert result.access_token == "fake.jwt.token"
        mock_auth_usecase.login_user.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_update_profile_success(self, auth_controller, mock_auth_usecase):
        """Test de mise à jour du profil réussie"""
        # Arrange
        from application.dtos.user_dtos import UserUpdateDTO
        update_data = UserUpdateDTO(username="newusername", email="new@example.com")
        mock_user = MagicMock(id=1, username="newusername", email="new@example.com", is_admin=False, is_active=True)
        mock_auth_usecase.update_user_profile.return_value = mock_user

        # Act
        result = await auth_controller.update_profile(1, update_data)

        # Assert
        assert result.username == "newusername"
        assert result.email == "new@example.com"
        mock_auth_usecase.update_user_profile.assert_awaited_once_with(1, update_data)


@pytest.mark.unit
class TestUserStatsController:
    """Tests du contrôleur des statistiques utilisateur"""

    @pytest.fixture
    def mock_user_stats_usecase(self):
        """Use case des stats mocké"""
        usecase = AsyncMock()
        usecase.get_user_stats = AsyncMock()
        usecase.delete_user_stats = AsyncMock()
        return usecase

    @pytest.fixture
    def user_stats_controller(self, mock_user_stats_usecase):
        """Contrôleur des stats avec mocks"""
        return UserStatsController(user_stats_usecase=mock_user_stats_usecase)

    @pytest.mark.asyncio
    async def test_get_user_stats_success(self, user_stats_controller, mock_user_stats_usecase):
        """Test de récupération des stats réussie"""
        # Arrange
        user_id = 1
        mock_stats = MagicMock(
            id=1,
            category=MagicMock(id=1, name="Python"),
            difficulty=MagicMock(id=1, name="Easy"),
            total_attempts=5,
            correct_answers=40,
            total_xp=200
        )
        mock_user_stats_usecase.get_user_stats.return_value = mock_stats

        # Act
        result = await user_stats_controller.get_user_stats(user_id)

        # Assert
        assert result == mock_stats
        mock_user_stats_usecase.get_user_stats.assert_awaited_once_with(user_id, category_id=None, difficulty_id=None)

    @pytest.mark.asyncio
    async def test_delete_user_stats_success(self, user_stats_controller, mock_user_stats_usecase):
        """Test de suppression des stats réussie"""
        # Arrange
        user_id = 1
        mock_result = MagicMock()
        mock_result.success = True
        mock_result.message = "Stats deleted"
        mock_result.deleted_count = 5
        mock_user_stats_usecase.delete_user_stats.return_value = mock_result

        # Act
        result = await user_stats_controller.delete_user_stats(user_id)

        # Assert
        assert result.success is True
        assert result.message == "Stats deleted"
        mock_user_stats_usecase.delete_user_stats.assert_awaited_once_with(user_id)


@pytest.mark.unit
class TestTypeController:
    """Tests du contrôleur des types/catégories"""

    @pytest.fixture
    def mock_type_usecase(self):
        """Use case des types mocké"""
        usecase = AsyncMock()
        usecase.get_categories = AsyncMock()
        usecase.get_difficulties = AsyncMock()
        return usecase

    @pytest.fixture
    def type_controller(self, mock_type_usecase):
        """Contrôleur des types avec mocks"""
        return TypeController(types_usecase=mock_type_usecase)

    @pytest.mark.asyncio
    async def test_get_categories_success(self, type_controller, mock_type_usecase):
        """Test de récupération des catégories réussie"""
        # Arrange
        mock_categories = [
            MagicMock(id=1, name="Python", description="Python programming"),
            MagicMock(id=2, name="JavaScript", description="JavaScript programming")
        ]
        mock_type_usecase.get_categories.return_value = mock_categories

        # Act
        result = await type_controller.get_categories()

        # Assert
        assert len(result) == 2
        assert result[0] == mock_categories[0]
        assert result[1] == mock_categories[1]
        mock_type_usecase.get_categories.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_get_difficulties_success(self, type_controller, mock_type_usecase):
        """Test de récupération des difficultés réussie"""
        # Arrange
        mock_difficulties = [
            MagicMock(id=1, name="Easy", xp_factor=1.0),
            MagicMock(id=2, name="Medium", xp_factor=1.5),
            MagicMock(id=3, name="Hard", xp_factor=2.0)
        ]
        mock_type_usecase.get_difficulties.return_value = mock_difficulties

        # Act
        result = await type_controller.get_difficulties()

        # Assert
        assert len(result) == 3
        assert result[0] == mock_difficulties[0]
        assert result[1] == mock_difficulties[1]
        mock_type_usecase.get_difficulties.assert_awaited_once()
