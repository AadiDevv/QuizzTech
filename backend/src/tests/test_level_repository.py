"""
Tests du LevelRepository
Couverture complète des méthodes de gestion des niveaux avec cache
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import List
from tortoise.exceptions import IntegrityError

from infrastructure.repositories.database.level_repository import LevelRepository
from domain.entities.types import Level
from application.dtos.common import DeleteResult


def setup_level_model_mock(mock_model, return_value):
    """Helper pour configurer le mock de LevelModel.all().order_by()"""
    mock_order_by = AsyncMock(return_value=return_value)
    mock_all = MagicMock()
    mock_all.order_by = mock_order_by
    mock_model.all = MagicMock(return_value=mock_all)


@pytest.mark.unit
class TestLevelRepository:
    """Tests du repository de gestion des niveaux"""

    @pytest.fixture
    def level_repository(self):
        """Repository de niveaux avec mocks"""
        return LevelRepository()

    @pytest.fixture
    def sample_level(self):
        """Niveau de test standard"""
        return Level(
            id=1,
            name="Débutant",
            min_xp=0,
            max_xp=100
        )

    @pytest.fixture
    def mock_level_model(self):
        """Modèle de niveau mocké"""
        model = MagicMock()
        model.id = 1
        model.name = "Débutant"
        model.min_xp = 0
        model.max_xp = 100
        return model

    @pytest.fixture
    def mock_level_models(self):
        """Liste de modèles de niveaux mockés"""
        models = []
        for i in range(3):
            model = MagicMock()
            model.id = i + 1
            model.name = f"Niveau {i + 1}"
            model.min_xp = i * 100
            model.max_xp = (i + 1) * 100 - 1
            models.append(model)
        return models

    @pytest.mark.asyncio
    async def test_get_all_levels_success(self, level_repository, mock_level_models):
        """Test de récupération de tous les niveaux avec cache"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_all_levels()

            # Assert
            assert len(result) == 3
            assert result[0].id == 1
            assert result[0].name == "Niveau 1"
            assert result[0].min_xp == 0
            assert result[0].max_xp == 99
            assert result[1].id == 2
            assert result[2].id == 3

    @pytest.mark.asyncio
    async def test_get_all_levels_uses_cache(self, level_repository, mock_level_models):
        """Test que le cache est utilisé lors du deuxième appel"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act - Premier appel (remplit le cache)
            result1 = await level_repository.get_all_levels()
            
            # Deuxième appel (utilise le cache)
            result2 = await level_repository.get_all_levels()

            # Assert
            assert len(result1) == 3
            assert len(result2) == 3
            # Le modèle ne devrait être appelé qu'une seule fois
            mock_model.all.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_all_levels_empty_list(self, level_repository):
        """Test de récupération de niveaux avec liste vide"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, [])

            # Act
            result = await level_repository.get_all_levels()

            # Assert
            assert len(result) == 0
            assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_get_level_by_id_success(self, level_repository, mock_level_models):
        """Test de récupération de niveau par ID"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_id(2)

            # Assert
            assert result is not None
            assert result.id == 2
            assert result.name == "Niveau 2"
            assert result.min_xp == 100
            assert result.max_xp == 199

    @pytest.mark.asyncio
    async def test_get_level_by_id_not_found(self, level_repository, mock_level_models):
        """Test de récupération de niveau par ID inexistant"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_id(999)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_get_level_by_xp_exact_match(self, level_repository, mock_level_models):
        """Test de récupération de niveau par XP avec correspondance exacte"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_xp(150)

            # Assert
            assert result is not None
            assert result.id == 2
            assert result.min_xp <= 150 <= result.max_xp

    @pytest.mark.asyncio
    async def test_get_level_by_xp_boundary_min(self, level_repository, mock_level_models):
        """Test de récupération de niveau par XP à la limite minimale"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_xp(100)

            # Assert
            assert result is not None
            assert result.id == 2
            assert result.min_xp == 100

    @pytest.mark.asyncio
    async def test_get_level_by_xp_boundary_max(self, level_repository, mock_level_models):
        """Test de récupération de niveau par XP à la limite maximale"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_xp(199)

            # Assert
            assert result is not None
            assert result.id == 2
            assert result.max_xp == 199

    @pytest.mark.asyncio
    async def test_get_level_by_xp_above_max(self, level_repository, mock_level_models):
        """Test de récupération de niveau par XP au-dessus du maximum"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_xp(500)

            # Assert
            assert result is not None
            assert result.id == 3  # Le niveau le plus élevé
            assert result.max_xp == 299

    @pytest.mark.asyncio
    async def test_get_level_by_xp_below_min(self, level_repository, mock_level_models):
        """Test de récupération de niveau par XP en dessous du minimum"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_level_by_xp(-50)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_get_level_by_xp_empty_levels(self, level_repository):
        """Test de récupération de niveau par XP avec liste vide"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, [])

            # Act
            result = await level_repository.get_level_by_xp(100)

            # Assert
            assert result is None

    @pytest.mark.asyncio
    async def test_get_default_level_success(self, level_repository, mock_level_models):
        """Test de récupération du niveau par défaut"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act
            result = await level_repository.get_default_level()

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Niveau 1"
            assert result.min_xp == 0

    @pytest.mark.asyncio
    async def test_get_default_level_empty_list(self, level_repository):
        """Test de récupération du niveau par défaut avec liste vide"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, [])

            # Act & Assert
            with pytest.raises(ValueError) as exc_info:
                await level_repository.get_default_level()
            
            assert "Aucun niveau par défaut trouvé" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_clear_cache(self, level_repository, mock_level_models):
        """Test de nettoyage du cache"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act - Premier appel (remplit le cache)
            await level_repository.get_all_levels()
            
            # Vérifier que le cache est rempli
            assert level_repository._levels_cache is not None
            
            # Nettoyer le cache
            level_repository.clear_cache()
            
            # Vérifier que le cache est vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_create_level_success(self, level_repository, sample_level):
        """Test de création de niveau"""
        # Arrange
        mock_created_model = MagicMock()
        mock_created_model.id = 1
        mock_created_model.name = "Débutant"
        mock_created_model.min_xp = 0
        mock_created_model.max_xp = 100
        
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            mock_model.create = AsyncMock(return_value=mock_created_model)

            # Act
            result = await level_repository.create_level(sample_level)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Débutant"
            assert result.min_xp == 0
            assert result.max_xp == 100
            mock_model.create.assert_awaited_once_with(
                name="Débutant",
                min_xp=0,
                max_xp=100
            )
            # Vérifier que le cache a été vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_update_level_success(self, level_repository, sample_level):
        """Test de mise à jour de niveau"""
        # Arrange
        mock_existing_model = MagicMock()
        mock_existing_model.id = 1
        mock_existing_model.name = "Débutant"
        mock_existing_model.min_xp = 0
        mock_existing_model.max_xp = 100
        mock_existing_model.save = AsyncMock()
        
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            mock_model.get = AsyncMock(return_value=mock_existing_model)

            # Act
            result = await level_repository.update_level(sample_level)

            # Assert
            assert result is not None
            assert result.id == 1
            assert result.name == "Débutant"
            assert result.min_xp == 0
            assert result.max_xp == 100
            mock_model.get.assert_awaited_once_with(id=1)
            mock_existing_model.save.assert_awaited_once()
            # Vérifier que le cache a été vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_delete_levels_success(self, level_repository):
        """Test de suppression de niveaux réussie"""
        # Arrange
        level_ids = [1, 2, 3]
        
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            mock_model.filter.return_value.delete = AsyncMock(return_value=3)

            # Act
            result = await level_repository.delete_levels(level_ids)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is True
            assert result.deleted_count == 3
            assert "Suppression de 3 niveau(x) réussie" in result.message
            mock_model.filter.assert_called_once_with(id__in=level_ids)
            # Vérifier que le cache a été vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_delete_levels_not_found(self, level_repository):
        """Test de suppression de niveaux inexistants"""
        # Arrange
        level_ids = [999, 1000]
        
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            mock_model.filter.return_value.delete = AsyncMock(return_value=0)

            # Act
            result = await level_repository.delete_levels(level_ids)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is False
            assert result.deleted_count == 0
            assert "Aucun niveau trouvé à supprimer" in result.message
            mock_model.filter.assert_called_once_with(id__in=level_ids)
            # Vérifier que le cache a été vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_delete_levels_empty_list(self, level_repository):
        """Test de suppression avec liste vide"""
        # Arrange
        level_ids = []
        
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            mock_model.filter.return_value.delete = AsyncMock(return_value=0)

            # Act
            result = await level_repository.delete_levels(level_ids)

            # Assert
            assert isinstance(result, DeleteResult)
            assert result.success is False
            assert result.deleted_count == 0
            mock_model.filter.assert_called_once_with(id__in=level_ids)
            # Vérifier que le cache a été vidé
            assert level_repository._levels_cache is None

    @pytest.mark.asyncio
    async def test_cache_concurrency(self, level_repository, mock_level_models):
        """Test de concurrence du cache"""
        # Arrange
        with patch('infrastructure.repositories.database.level_repository.LevelModel') as mock_model:
            setup_level_model_mock(mock_model, mock_level_models)

            # Act - Appels concurrents
            import asyncio
            results = await asyncio.gather(
                level_repository.get_all_levels(),
                level_repository.get_all_levels(),
                level_repository.get_all_levels()
            )

            # Assert
            assert len(results) == 3
            for result in results:
                assert len(result) == 3
                assert result[0].id == 1
            # Le modèle ne devrait être appelé qu'une seule fois malgré les appels concurrents
            mock_model.all.assert_called_once()
