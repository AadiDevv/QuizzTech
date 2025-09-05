"""
Tests du TypesUseCase
Couverture complète des méthodes de gestion des catégories et difficultés
"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from typing import List

from application.usecases.types_usecase import TypeUseCase
from application.dtos.types_dtos import CategoryCreateDTO, DifficultyCreateDTO
from domain.entities.types import Category, Difficulty


@pytest.mark.unit
class TestTypeUseCase:
    """Tests du use case de gestion des types (catégories et difficultés)"""

    @pytest.fixture
    def mock_type_repository(self):
        """Repository des types mocké"""
        repo = AsyncMock()
        repo.cat_find_all = AsyncMock()
        repo.diff_find_all = AsyncMock()
        repo.cat_create = AsyncMock()
        repo.diff_create_difficulty = AsyncMock()
        repo.cat_delete = AsyncMock()
        repo.diff_delete = AsyncMock()
        return repo

    @pytest.fixture
    def types_usecase(self, mock_type_repository):
        """Use case des types avec repository mocké"""
        return TypeUseCase(mock_type_repository)

    @pytest.mark.asyncio
    async def test_get_categories_success(self, types_usecase, mock_type_repository):
        """Test de récupération des catégories réussie"""
        # Arrange
        from domain.entities.types import Category
        mock_categories = [
            Category(
                id=1,
                name="Python",
                source="external",
                isTag=False,
                external_id=123
            ),
            Category(
                id=2,
                name="JavaScript",
                source="internal",
                isTag=False,
                external_id=None
            )
        ]
        mock_type_repository.cat_find_all.return_value = mock_categories

        # Act
        result = await types_usecase.get_categories()

        # Assert
        assert len(result) == 2
        assert result[0].id == 1
        assert result[0].name == "Python"
        assert result[0].source == "external"
        assert result[0].external_id == 123
        assert result[0].user_attemps_nb is None
        
        assert result[1].id == 2
        assert result[1].name == "JavaScript"
        assert result[1].source == "internal"
        assert result[1].external_id is None
        assert result[1].user_attemps_nb is None
        
        mock_type_repository.cat_find_all.assert_awaited_once_with(None)

    @pytest.mark.asyncio
    async def test_get_categories_with_user(self, types_usecase, mock_type_repository):
        """Test de récupération des catégories avec utilisateur spécifique"""
        # Arrange
        user_id = 42
        from domain.entities.types import Category
        mock_categories = [
            Category(
                id=1,
                name="Python",
                source="external",
                isTag=False,
                external_id=123
            )
        ]
        mock_type_repository.cat_find_all.return_value = mock_categories

        # Act
        result = await types_usecase.get_categories(user_id)

        # Assert
        assert len(result) == 1
        assert result[0].user_attemps_nb is None
        mock_type_repository.cat_find_all.assert_awaited_once_with(user_id)

    @pytest.mark.asyncio
    async def test_create_category_success(self, types_usecase, mock_type_repository):
        """Test de création de catégorie réussie"""
        # Arrange
        category_dto = CategoryCreateDTO(
            name="New Category",
            source="internal",
            external_id=456
        )
        mock_type_repository.cat_create.return_value = None

        # Act
        result = await types_usecase.create_category(category_dto)

        # Assert
        assert isinstance(result, Category)
        assert result.name == "New Category"
        assert result.source == "internal"
        assert result.external_id == 456
        mock_type_repository.cat_create.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_get_difficulties_success(self, types_usecase, mock_type_repository):
        """Test de récupération des difficultés réussie"""
        # Arrange
        from domain.entities.types import Difficulty
        mock_difficulties = [
            Difficulty(
                id=1,
                name="Easy",
                xp_factor=1.0
            ),
            Difficulty(
                id=2,
                name="Medium",
                xp_factor=1.5
            ),
            Difficulty(
                id=3,
                name="Hard",
                xp_factor=2.0
            )
        ]
        mock_type_repository.diff_find_all.return_value = mock_difficulties

        # Act
        result = await types_usecase.get_difficulties()

        # Assert
        assert len(result) == 3
        assert result[0].id == 1
        assert result[0].name == "Easy"
        assert result[0].xp_factor == 1.0
        assert result[0].user_attemps_nb is None
        
        assert result[1].id == 2
        assert result[1].name == "Medium"
        assert result[1].xp_factor == 1.5
        assert result[1].user_attemps_nb is None
        
        assert result[2].id == 3
        assert result[2].name == "Hard"
        assert result[2].xp_factor == 2.0
        assert result[2].user_attemps_nb is None
        
        mock_type_repository.diff_find_all.assert_awaited_once_with(None)

    @pytest.mark.asyncio
    async def test_get_difficulties_with_user(self, types_usecase, mock_type_repository):
        """Test de récupération des difficultés avec utilisateur spécifique"""
        # Arrange
        user_id = 42
        from domain.entities.types import Difficulty
        mock_difficulties = [
            Difficulty(
                id=1,
                name="Easy",
                xp_factor=1.0
            )
        ]
        mock_type_repository.diff_find_all.return_value = mock_difficulties

        # Act
        result = await types_usecase.get_difficulties(user_id)

        # Assert
        assert len(result) == 1
        assert result[0].user_attemps_nb is None
        mock_type_repository.diff_find_all.assert_awaited_once_with(user_id)

    @pytest.mark.asyncio
    async def test_create_difficulty_success(self, types_usecase, mock_type_repository):
        """Test de création de difficulté réussie"""
        # Arrange
        difficulty_dto = DifficultyCreateDTO(
            name="Expert",
            xp_factor=3.0
        )
        mock_difficulty = MagicMock(
            id=4,
            name="Expert",
            xp_factor=3.0
        )
        mock_type_repository.diff_create_difficulty.return_value = mock_difficulty

        # Act
        result = await types_usecase.create_difficulty(difficulty_dto)

        # Assert
        assert result == mock_difficulty
        mock_type_repository.diff_create_difficulty.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_delete_categories_success(self, types_usecase, mock_type_repository):
        """Test de suppression de catégories réussie"""
        # Arrange
        category_names = ["Python", "JavaScript"]
        mock_delete_result = MagicMock(
            success=True,
            message="Categories deleted successfully",
            deleted_count=2
        )
        mock_type_repository.cat_delete.return_value = mock_delete_result

        # Act
        result = await types_usecase.delete_categories(category_names)

        # Assert
        assert result["success"] is True
        assert result["message"] == "Categories deleted successfully"
        assert result["deleted_count"] == 2
        mock_type_repository.cat_delete.assert_awaited_once_with(category_names)

    @pytest.mark.asyncio
    async def test_delete_categories_failure(self, types_usecase, mock_type_repository):
        """Test de suppression de catégories échouée"""
        # Arrange
        category_names = ["NonExistent"]
        mock_delete_result = MagicMock(
            success=False,
            message="Categories not found",
            deleted_count=0
        )
        mock_type_repository.cat_delete.return_value = mock_delete_result

        # Act
        result = await types_usecase.delete_categories(category_names)

        # Assert
        assert result["success"] is False
        assert result["message"] == "Categories not found"
        assert result["deleted_count"] == 0
        mock_type_repository.cat_delete.assert_awaited_once_with(category_names)

    @pytest.mark.asyncio
    async def test_delete_difficulties_success(self, types_usecase, mock_type_repository):
        """Test de suppression de difficultés réussie"""
        # Arrange
        difficulty_names = ["Easy", "Medium"]
        mock_delete_result = MagicMock(
            success=True,
            message="Difficulties deleted successfully",
            deleted_count=2
        )
        mock_type_repository.diff_delete.return_value = mock_delete_result

        # Act
        result = await types_usecase.delete_difficulties(difficulty_names)

        # Assert
        assert result["success"] is True
        assert result["message"] == "Difficulties deleted successfully"
        assert result["deleted_count"] == 2
        mock_type_repository.diff_delete.assert_awaited_once_with(difficulty_names)

    @pytest.mark.asyncio
    async def test_delete_difficulties_failure(self, types_usecase, mock_type_repository):
        """Test de suppression de difficultés échouée"""
        # Arrange
        difficulty_names = ["NonExistent"]
        mock_delete_result = MagicMock(
            success=False,
            message="Difficulties not found",
            deleted_count=0
        )
        mock_type_repository.diff_delete.return_value = mock_delete_result

        # Act
        result = await types_usecase.delete_difficulties(difficulty_names)

        # Assert
        assert result["success"] is False
        assert result["message"] == "Difficulties not found"
        assert result["deleted_count"] == 0
        mock_type_repository.diff_delete.assert_awaited_once_with(difficulty_names)

    @pytest.mark.asyncio
    async def test_empty_categories_list(self, types_usecase, mock_type_repository):
        """Test de récupération avec liste de catégories vide"""
        # Arrange
        mock_type_repository.cat_find_all.return_value = []

        # Act
        result = await types_usecase.get_categories()

        # Assert
        assert len(result) == 0
        assert isinstance(result, list)
        mock_type_repository.cat_find_all.assert_awaited_once_with(None)

    @pytest.mark.asyncio
    async def test_empty_difficulties_list(self, types_usecase, mock_type_repository):
        """Test de récupération avec liste de difficultés vide"""
        # Arrange
        mock_type_repository.diff_find_all.return_value = []

        # Act
        result = await types_usecase.get_difficulties()

        # Assert
        assert len(result) == 0
        assert isinstance(result, list)
        mock_type_repository.diff_find_all.assert_awaited_once_with(None)
