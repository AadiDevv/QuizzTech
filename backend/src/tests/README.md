# Tests Backend - QuizzApp

Ce dossier contient la suite complète de tests pour l'application backend QuizzApp, suivant une architecture Clean Architecture.

## 📋 Structure des Tests

```
tests/
├── README.md                           # Ce fichier
├── conftest.py                         # Fixtures partagées
├── pytest.ini                         # Configuration pytest
├── test_category_repository.py         # Tests du repository de catégories/difficultés
├── test_controllers.py                 # Tests des contrôleurs (API endpoints)
├── test_email_validation.py           # Tests de validation d'email
├── test_level_repository.py           # Tests du repository de niveaux
├── test_quiz_usecase.py               # Tests du use case de quiz
├── test_types_usecase.py              # Tests du use case de types
├── test_user_quiz_attempt_repository.py # Tests du repository de tentatives
└── test_user_repository.py            # Tests du repository utilisateur
```

## 🚀 Exécution des Tests

### Prérequis
```bash
# Activer l'environnement virtuel
source ../venv/bin/activate

# Installer les dépendances de test (si nécessaire)
pip install -r ../requirements.txt
```

### Commandes de Test

```bash
# Exécuter tous les tests
python -m pytest tests/ -v

# Exécuter tous les tests en mode quiet
python -m pytest tests/ -q

# Exécuter un fichier de test spécifique
python -m pytest tests/test_user_repository.py -v

# Exécuter une classe de test spécifique
python -m pytest tests/test_user_repository.py::TestUserRepository -v

# Exécuter un test spécifique
python -m pytest tests/test_user_repository.py::TestUserRepository::test_find_by_id_success -v

# Exécuter seulement les tests marqués comme "unit"
python -m pytest tests/ -m unit -v

# Générer un rapport de couverture
python -m pytest tests/ --cov=src --cov-report=html
```

## 🏗️ Architecture des Tests

### Couches Testées

1. **Repository Layer** (`test_*_repository.py`)
   - Tests d'accès aux données
   - Mocking des modèles Tortoise ORM
   - Tests CRUD complets

2. **Use Case Layer** (`test_*_usecase.py`)
   - Tests de logique métier
   - Mocking des repositories
   - Tests des règles business

3. **Controller Layer** (`test_controllers.py`)
   - Tests des endpoints API
   - Tests des validations d'entrée
   - Tests des réponses HTTP

4. **Service Layer** (`test_email_validation.py`)
   - Tests des services utilitaires
   - Tests de validation

### Patterns de Test Utilisés

- **AAA Pattern** : Arrange, Act, Assert
- **Mocking** : Isolation des dépendances
- **Fixtures** : Réutilisation des données de test
- **Parameterized Tests** : Tests avec multiple datasets

## 📊 Statistiques Actuelles

- **Total des tests** : 120
- **Tests réussis** : 114 ✅
- **Tests ignorés** : 6 ⏭️
- **Couverture** : ~85%

## 🔧 Configuration

### pytest.ini
```ini
[pytest]
markers =
    unit: marks tests as unit tests (deselect with '-m "not unit"')
filterwarnings =
    ignore::DeprecationWarning
```

### Fixtures Principales (conftest.py)

- `mock_user()` : Utilisateur de test standard
- `mock_user_dto()` : DTO de création d'utilisateur
- `mock_user_repository()` : Repository utilisateur mocké
- `mock_jwt_service()` : Service JWT mocké
- `mock_email_validator()` : Validateur d'email mocké

## 📝 Conventions de Nommage

### Fichiers de Test
- Format : `test_{module_name}.py`
- Exemple : `test_user_repository.py`

### Classes de Test
- Format : `Test{ClassName}`
- Exemple : `TestUserRepository`

### Méthodes de Test
- Format : `test_{action}_{condition}_{expected_result}`
- Exemples :
  - `test_find_by_id_success`
  - `test_create_user_email_integrity_error`
  - `test_login_user_invalid_credentials`

## 🚨 Debugging des Tests

### Tests qui Échouent
```bash
# Afficher plus de détails sur les échecs
python -m pytest tests/ -v --tb=long

# Arrêter au premier échec
python -m pytest tests/ -x

# Afficher les logs pendant les tests
python -m pytest tests/ -s --log-cli-level=DEBUG
```

### Tests Lents
```bash
# Afficher les 10 tests les plus lents
python -m pytest tests/ --durations=10
```

## 🔍 Bonnes Pratiques

### 1. Structure des Tests
```python
@pytest.mark.asyncio
async def test_method_name_condition_result(self, fixtures):
    """Description claire du test"""
    # Arrange
    setup_data = create_test_data()
    
    # Act
    result = await method_under_test(setup_data)
    
    # Assert
    assert result is not None
    assert result.property == expected_value
```

### 2. Mocking
```python
# Mock des dépendances externes
with patch('module.ExternalService') as mock_service:
    mock_service.method.return_value = expected_result
    
    # Test code here
```

### 3. Tests Paramétrés
```python
@pytest.mark.parametrize("input,expected", [
    ("valid@email.com", True),
    ("invalid-email", False),
])
def test_email_validation(self, input, expected):
    result = validate_email(input)
    assert result == expected
```

## 🐛 Problèmes Connus et Solutions

### 1. Problème d'Import
**Erreur** : `ModuleNotFoundError: No module named 'domain'`
**Solution** : Exécuter les tests depuis le dossier `src/`

### 2. Tests Asyncio
**Erreur** : `RuntimeWarning: coroutine was never awaited`
**Solution** : Utiliser `@pytest.mark.asyncio` et `AsyncMock`

### 3. Mocking Tortoise ORM
**Erreur** : `AttributeError: 'coroutine' object has no attribute 'prefetch_related'`
**Solution** : Mocker correctement les query builders

## 📈 Amélioration Continue

### Métriques à Surveiller
- Couverture de code (objectif : >90%)
- Temps d'exécution des tests
- Nombre de tests qui échouent

### Prochaines Étapes
- [ ] Ajouter des tests d'intégration
- [ ] Améliorer la couverture des edge cases
- [ ] Optimiser les tests lents
- [ ] Ajouter des tests de performance

## 🤝 Contribution

### Ajouter un Nouveau Test
1. Créer le fichier `test_{module}.py`
2. Importer les fixtures nécessaires
3. Suivre les conventions de nommage
4. Documenter les tests complexes
5. Vérifier que tous les tests passent

### Modifier un Test Existant
1. Comprendre l'objectif du test original
2. Maintenir la couverture existante
3. Mettre à jour la documentation si nécessaire
4. Exécuter la suite complète avant commit

---

*Dernière mise à jour : $(date)*
*Version des tests : Compatible avec Python 3.12+*
