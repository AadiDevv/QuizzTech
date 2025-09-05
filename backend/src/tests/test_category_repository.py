"""
Tests du CategoryRepository
Couverture complète des méthodes de gestion des catégories et difficultés
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List

from infrastructure.repositories.database.category_repository import TypeRepository
from domain.entities.types import Category, Difficulty
from application.dtos.common import DeleteResult


@pytest.mark.unit
class TestCategoryRepository:
    """Tests du repository de gestion des catégories et difficultés"""

    @pytest.fixture
    def category_repository(self):
        """Repository de catégories avec mocks"""
        return TypeRepository()

    @pytest.fixture
    def mock_category_model(self):
        """Modèle catégorie mocké"""
        model = MagicMock()
        model.id = 1
        model.name = "Python"
        model.source = "external"
        model.external_id = 123
        return model

    @pytest.fixture
    def mock_difficulty_model(self):
        """Modèle difficulté mocké"""
        model = MagicMock()
        model.id = 1
        model.name = "Easy"
        model.xp_factor = 1.0
        return model

    @pytest.fixture
    def sample_category(self):
        """Catégorie de test standard"""
        return Category(
            id=1,
            name="Python",
            source="external",
            isTag=False,
            external_id=123
        )

    @pytest.fixture
    def sample_difficulty(self):
        """Difficulté de test standard"""
        return Difficulty(
            id=1,
            name="Easy",
            xp_factor=1.0
        )

    @pytest.mark.asyncio
    async def test_cat_find_all_without_user(self, category_repository, mock_category_model):
        """Test de récupération de toutes les catégories sans utilisateur"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_model.all = AsyncMock(return_value=[mock_category_model])

            # Act
            result = await category_repository.cat_find_all()

            # Assert
            assert len(result) == 1
            assert result[0].id == 1
            assert result[0].name == "Python"
            assert result[0].source == "external"
            assert result[0].external_id == 123
            assert result[0].user_attemps_nb is None

    @pytest.mark.asyncio
    async def test_cat_find_all_with_user(self, category_repository, mock_category_model):
        """Test de récupération de toutes les catégories avec utilisateur"""
        # Arrange
        user_id = 42
        mock_category_model.attempt_count = 5
        
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_annotate = AsyncMock(return_value=[mock_category_model])
            mock_model.all = MagicMock()
            mock_model.all.return_value.annotate = mock_annotate

            # Act
            result = await category_repository.cat_find_all(user_id)

            # Assert
            assert len(result) == 1
            assert result[0].id == 1
            assert result[0].name == "Python"
            assert result[0].user_attemps_nb == 5

    @pytest.mark.asyncio
    async def test_cat_find_by_id_success(self, category_repository, mock_category_model):
        """Test de recherche de catégorie par ID réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=mock_category_model)

            # Act
            result = await category_repository.cat_find_by_id(1)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Python"
            assert result.source == "external"
            assert result.external_id == 123

    @pytest.mark.asyncio
    async def test_cat_find_by_id_not_found(self, category_repository):
        """Test de recherche de catégorie par ID inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=None)

            # Act
            result = await category_repository.cat_find_by_id(999)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_cat_create_success(self, category_repository, sample_category, mock_category_model):
        """Test de création de catégorie réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_model.create = AsyncMock(return_value=mock_category_model)

            # Act
            result = await category_repository.cat_create(sample_category)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Python"
            assert result.source == "external"
            assert result.external_id == 123
            mock_model.create.assert_awaited_once_with(
                name="Python", source="external", external_id=123, isTag=False
            )

    @pytest.mark.asyncio
    async def test_cat_update_success(self, category_repository, sample_category):
        """Test de mise à jour de catégorie réussie"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (1, [{"id": 1, "name": "Python Updated", "source": "internal", "external_id": 456}])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.cat_update(sample_category)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Python Updated"
            assert result.source == "internal"
            assert result.external_id == 456
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_cat_update_not_found(self, category_repository, sample_category):
        """Test de mise à jour de catégorie inexistante"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (0, [])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.cat_update(sample_category)

            # Assert
            assert result is None
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_cat_delete_success(self, category_repository):
        """Test de suppression de catégories réussie"""
        # Arrange
        category_names = ["Python", "JavaScript"]
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (2, [{"id": 1, "name": "Python"}, {"id": 2, "name": "JavaScript"}])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.cat_delete(category_names)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is True
            assert result.deleted_count == 2
            assert "deleted successfully" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_cat_delete_not_found(self, category_repository):
        """Test de suppression de catégories inexistantes"""
        # Arrange
        category_names = ["NonExistent"]
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (0, [])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.cat_delete(category_names)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is False
            assert result.deleted_count == 0
            assert "No categories found" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_diff_find_all_without_user(self, category_repository, mock_difficulty_model):
        """Test de récupération de toutes les difficultés sans utilisateur"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_model.all = AsyncMock(return_value=[mock_difficulty_model])

            # Act
            result = await category_repository.diff_find_all()

            # Assert
            assert len(result) == 1
            assert result[0].id == 1
            assert result[0].name == "Easy"
            assert result[0].xp_factor == 1.0
            assert result[0].user_attemps_nb is None

    @pytest.mark.asyncio
    async def test_diff_find_all_with_user(self, category_repository, mock_difficulty_model):
        """Test de récupération de toutes les difficultés avec utilisateur"""
        # Arrange
        user_id = 42
        mock_difficulty_model.attempt_count = 10
        
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_annotate = AsyncMock(return_value=[mock_difficulty_model])
            mock_model.all = MagicMock()
            mock_model.all.return_value.annotate = mock_annotate

            # Act
            result = await category_repository.diff_find_all(user_id)

            # Assert
            assert len(result) == 1
            assert result[0].id == 1
            assert result[0].name == "Easy"
            assert result[0].xp_factor == 1.0
            assert result[0].user_attemps_nb == 10

    @pytest.mark.asyncio
    async def test_diff_find_by_id_success(self, category_repository, mock_difficulty_model):
        """Test de recherche de difficulté par ID réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=mock_difficulty_model)

            # Act
            result = await category_repository.diff_find_by_id(1)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Easy"
            assert result.xp_factor == 1.0

    @pytest.mark.asyncio
    async def test_diff_find_by_id_not_found(self, category_repository):
        """Test de recherche de difficulté par ID inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_model.get_or_none = AsyncMock(return_value=None)

            # Act
            result = await category_repository.diff_find_by_id(999)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_diff_create_difficulty_success(self, category_repository, sample_difficulty, mock_difficulty_model):
        """Test de création de difficulté réussie"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_model.create = AsyncMock(return_value=mock_difficulty_model)

            # Act
            result = await category_repository.diff_create_difficulty(sample_difficulty)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Easy"
            assert result.xp_factor == 1.0
            mock_model.create.assert_awaited_once_with(
                name="Easy", xp_factor=1.0
            )

    @pytest.mark.asyncio
    async def test_diff_update_success(self, category_repository, sample_difficulty):
        """Test de mise à jour de difficulté réussie"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (1, [{"id": 1, "name": "Hard", "xp_factor": 2.0}])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.diff_update(sample_difficulty)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Hard"
            assert result.xp_factor == 2.0
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_diff_update_not_found(self, category_repository, sample_difficulty):
        """Test de mise à jour de difficulté inexistante"""
        # Arrange
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (0, [])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.diff_update(sample_difficulty)

            # Assert
            assert result is None
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_diff_delete_success(self, category_repository):
        """Test de suppression de difficultés réussie"""
        # Arrange
        difficulty_names = ["Easy", "Medium"]
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = (2, [{"name": "Easy", "id": 1}, {"name": "Medium", "id": 2}])
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.diff_delete(difficulty_names)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is True
            assert result.deleted_count == 2
            assert "deleted successfully" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_diff_delete_not_found(self, category_repository):
        """Test de suppression de difficultés inexistantes"""
        # Arrange
        difficulty_names = ["NonExistent"]
        mock_connection = AsyncMock()
        mock_connection.execute_query.return_value = []
        
        with patch('infrastructure.repositories.database.category_repository.in_transaction') as mock_transaction:
            mock_transaction.return_value.__aenter__.return_value = mock_connection

            # Act
            result = await category_repository.diff_delete(difficulty_names)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is False
            assert result.deleted_count == 0
            assert "No difficulties found" in result.message
            mock_connection.execute_query.assert_called_once()

    @pytest.mark.asyncio
    async def test_cat_find_all_empty_list(self, category_repository):
        """Test de récupération de catégories avec liste vide"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.CategoryModel') as mock_model:
            mock_model.all = AsyncMock(return_value=[])

            # Act
            result = await category_repository.cat_find_all()

            # Assert
            assert len(result) == 0
            assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_diff_find_all_empty_list(self, category_repository):
        """Test de récupération de difficultés avec liste vide"""
        # Arrange
        with patch('infrastructure.repositories.database.category_repository.DifficultyModel') as mock_model:
            mock_model.all = AsyncMock(return_value=[])

            # Act
            result = await category_repository.diff_find_all()

            # Assert
            assert len(result) == 0
            assert isinstance(result, list)
