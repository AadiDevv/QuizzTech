"""
Tests du UserRepository
Couverture complète des méthodes de gestion des utilisateurs
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from tortoise.exceptions import IntegrityError

from infrastructure.repositories.database.user_repository import UserRepository
from domain.entities.user import User
from application.dtos.common import DeleteResult


@pytest.mark.unit
class TestUserRepository:
    """Tests du repository de gestion des utilisateurs"""

    @pytest.fixture
    def user_repository(self):
        """Repository utilisateur avec mocks"""
        return UserRepository()

    @pytest.fixture
    def mock_user_model(self):
        """Modèle utilisateur mocké"""
        model = MagicMock()
        model.id = 1
        model.email = "test@example.com"
        model.username = "testuser"
        model.is_admin = False
        model.is_active = True
        model.created_at = "2024-01-01T00:00:00"
        model.updated_at = "2024-01-01T00:00:00"
        model.password_hash = "hashed_password"
        return model

    @pytest.fixture
    def sample_user(self):
        """Utilisateur de test standard"""
        return User(
            id=1,
            email="test@example.com",
            username="testuser",
            is_active=True
        )

    @pytest.mark.asyncio
    async def test_find_by_id_success(self, user_repository, mock_user_model):
        """Test de recherche d'utilisateur par ID réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=mock_user_model)

            # Act
            result = await user_repository.find_by_id(1)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.email == "test@example.com"
            assert result.username == "testuser"
            assert result.is_admin is False
            mock_model.get_or_none.assert_awaited_once_with(id=1)

    @pytest.mark.asyncio
    async def test_find_by_id_not_found(self, user_repository):
        """Test de recherche d'utilisateur par ID inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=None)

            # Act
            result = await user_repository.find_by_id(999)

            # Assert
            assert result is None
            mock_model.get_or_none.assert_awaited_once_with(id=999)

    @pytest.mark.asyncio
    async def test_find_by_email_success(self, user_repository, mock_user_model):
        """Test de recherche d'utilisateur par email réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=mock_user_model)

            # Act
            result = await user_repository.find_by_email("test@example.com")

            # Assert
            assert result is not None
            assert result.email == "test@example.com"
            assert result.username == "testuser"
            mock_model.get_or_none.assert_awaited_once_with(email="test@example.com")

    @pytest.mark.asyncio
    async def test_find_by_email_not_found(self, user_repository):
        """Test de recherche d'utilisateur par email inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=None)

            # Act
            result = await user_repository.find_by_email("nonexistent@example.com")

            # Assert
            assert result is None
            mock_model.get_or_none.assert_awaited_once_with(email="nonexistent@example.com")

    @pytest.mark.asyncio
    async def test_find_by_username_success(self, user_repository, mock_user_model):
        """Test de recherche d'utilisateur par username réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_filter = AsyncMock()
            mock_filter.first = AsyncMock(return_value=mock_user_model)
            mock_model.filter = MagicMock(return_value=mock_filter)

            # Act
            result = await user_repository.find_by_username("testuser")

            # Assert
            assert result is not None
            assert result.username == "testuser"
            assert result.email == "test@example.com"
            mock_model.filter.assert_called_once_with(username="testuser")

    @pytest.mark.asyncio
    async def test_find_by_username_not_found(self, user_repository):
        """Test de recherche d'utilisateur par username inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_filter = AsyncMock()
            mock_filter.first = AsyncMock(return_value=None)
            mock_model.filter = MagicMock(return_value=mock_filter)

            # Act
            result = await user_repository.find_by_username("nonexistent")

            # Assert
            assert result is None
            mock_model.filter.assert_called_once_with(username="nonexistent")

    @pytest.mark.asyncio
    async def test_create_user_success(self, user_repository, sample_user, mock_user_model):
        """Test de création d'utilisateur réussie"""
        # Arrange
        password_hash = "hashed_password"
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.create = AsyncMock(return_value=mock_user_model)

            # Act
            result = await user_repository.create_user(sample_user, password_hash)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.email == "test@example.com"
            assert result.username == "testuser"
            mock_model.create.assert_awaited_once_with(
                email="test@example.com",
                username="testuser",
                password_hash="hashed_password",
                is_active=True
            )

    @pytest.mark.asyncio
    async def test_create_user_email_integrity_error(self, user_repository, sample_user):
        """Test de création d'utilisateur avec email déjà utilisé"""
        # Arrange
        password_hash = "hashed_password"
        integrity_error = IntegrityError("UNIQUE constraint failed: users.email")
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.create = AsyncMock(side_effect=integrity_error)

            # Act & Assert
            with pytest.raises(ValueError) as exc_info:
                await user_repository.create_user(sample_user, password_hash)
            
            assert "Email déjà utilisé" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_user_username_integrity_error(self, user_repository, sample_user):
        """Test de création d'utilisateur avec username déjà utilisé"""
        # Arrange
        password_hash = "hashed_password"
        integrity_error = IntegrityError("UNIQUE constraint failed: users.username")
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.create = AsyncMock(side_effect=integrity_error)

            # Act & Assert
            with pytest.raises(ValueError) as exc_info:
                await user_repository.create_user(sample_user, password_hash)
            
            assert "Nom d'utilisateur déjà utilisé" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_user_other_integrity_error(self, user_repository, sample_user):
        """Test de création d'utilisateur avec autre erreur d'intégrité"""
        # Arrange
        password_hash = "hashed_password"
        integrity_error = IntegrityError("Other constraint failed")
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.create = AsyncMock(side_effect=integrity_error)

            # Act & Assert
            with pytest.raises(IntegrityError):
                await user_repository.create_user(sample_user, password_hash)

    @pytest.mark.asyncio
    async def test_get_password_hash_success(self, user_repository, mock_user_model):
        """Test de récupération du hash de mot de passe réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_filter = AsyncMock()
            mock_filter.first = AsyncMock(return_value=mock_user_model)
            mock_model.filter = MagicMock(return_value=mock_filter)

            # Act
            result = await user_repository.get_password_hash("test@example.com")

            # Assert
            assert result == "hashed_password"
            mock_model.filter.assert_called_once_with(email="test@example.com")

    @pytest.mark.asyncio
    async def test_get_password_hash_not_found(self, user_repository):
        """Test de récupération du hash de mot de passe pour utilisateur inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_filter = AsyncMock()
            mock_filter.first = AsyncMock(return_value=None)
            mock_model.filter = MagicMock(return_value=mock_filter)

            # Act
            result = await user_repository.get_password_hash("nonexistent@example.com")

            # Assert
            assert result is None
            mock_model.filter.assert_called_once_with(email="nonexistent@example.com")

    @pytest.mark.asyncio
    async def test_update_user_success(self, user_repository, sample_user, mock_user_model):
        """Test de mise à jour d'utilisateur réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get = AsyncMock(return_value=mock_user_model)
            mock_user_model.save = AsyncMock()

            # Act
            result = await user_repository.update_user(sample_user)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.email == "test@example.com"
            assert result.username == "testuser"
            mock_model.get.assert_awaited_once_with(id=1)
            mock_user_model.save.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_update_user_with_is_active(self, user_repository, mock_user_model):
        """Test de mise à jour d'utilisateur avec is_active"""
        # Arrange
        user = User(
            id=1,
            email="test@example.com",
            username="testuser",
            is_active=False
        )
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get = AsyncMock(return_value=mock_user_model)
            mock_user_model.save = AsyncMock()

            # Act
            result = await user_repository.update_user(user)

            # Assert
            assert result is not None
            mock_model.get.assert_awaited_once_with(id=1)
            mock_user_model.save.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_delete_user_success(self, user_repository):
        """Test de suppression d'utilisateur réussie"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (1, [{"id": 1}])
        
        with patch('infrastructure.repositories.database.user_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await user_repository.delete_user(1)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is True
            assert result.deleted_count == 1
            assert "deleted successfully" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, user_repository):
        """Test de suppression d'utilisateur inexistant"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (0, [])
        
        with patch('infrastructure.repositories.database.user_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await user_repository.delete_user(999)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is False
            assert result.deleted_count == 0
            assert "not found" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_find_by_id_with_admin_user(self, user_repository):
        """Test de recherche d'utilisateur admin par ID"""
        # Arrange
        admin_user_model = MagicMock()
        admin_user_model.id = 1
        admin_user_model.email = "admin@example.com"
        admin_user_model.username = "admin"
        admin_user_model.is_admin = True
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=admin_user_model)

            # Act
            result = await user_repository.find_by_id(1)

            # Assert
            assert result is not None
            assert result.is_admin is True
            assert result.email == "admin@example.com"

    @pytest.mark.asyncio
    async def test_find_by_email_with_admin_user(self, user_repository):
        """Test de recherche d'utilisateur admin par email"""
        # Arrange
        admin_user_model = MagicMock()
        admin_user_model.id = 1
        admin_user_model.email = "admin@example.com"
        admin_user_model.username = "admin"
        admin_user_model.is_admin = True
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=admin_user_model)

            # Act
            result = await user_repository.find_by_email("admin@example.com")

            # Assert
            assert result is not None
            assert result.is_admin is True
            assert result.email == "admin@example.com"

    @pytest.mark.asyncio
    async def test_find_by_username_with_admin_user(self, user_repository):
        """Test de recherche d'utilisateur admin par username"""
        # Arrange
        admin_user_model = MagicMock()
        admin_user_model.id = 1
        admin_user_model.email = "admin@example.com"
        admin_user_model.username = "admin"
        admin_user_model.is_admin = True
        
        with patch('infrastructure.repositories.database.user_repository.UserModel') as mock_model:
            mock_filter = AsyncMock()
            mock_filter.first = AsyncMock(return_value=admin_user_model)
            mock_model.filter = MagicMock(return_value=mock_filter)

            # Act
            result = await user_repository.find_by_username("admin")

            # Assert
            assert result is not None
            assert result.is_admin is True
            assert result.username == "admin"
