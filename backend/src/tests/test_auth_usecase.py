# pytest -s --log-cli-level=INFO

import logging
import pytest
from unittest.mock import AsyncMock, MagicMock
from application.usecases.auth_usecase import AuthUseCase
from domain.entities.user import User
from application.dtos.user_dtos import UserCreateDTO, UserLoginDTO

# Configuration simple du logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@pytest.mark.asyncio
async def test_register_user_success():

    logger.info("Test => Inscription succès (username + email + mot de passe valide)")
    
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None
    mock_repo.find_by_username.return_value = None
    mock_repo.create_user.return_value = User(
        id=1, username="johndoe", email="john@example.com"
    )

    mock_jwt_service = MagicMock()
    mock_jwt_service.hash_password.return_value = "hashed_pwd"
    mock_jwt_service.create_access_token.return_value = "fake.jwt.token"

    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True, normalized_email="john@example.com", errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    user_dto = UserCreateDTO(
        username="johndoe",
        email="john@example.com",
        password="securepwd"
    )
    user, token = await auth_usecase.register_user(user_dto)

    assert user.username == "johndoe"
    assert token == "fake.jwt.token"
    mock_repo.create_user.assert_awaited_once()
    mock_jwt_service.hash_password.assert_called_once_with("securepwd")


@pytest.mark.asyncio
async def test_register_succeeds_with_password_longer_than_6():
    logger.info("Test => Inscription succès avec mot de passe > 6 caractères")

    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None
    mock_repo.find_by_username.return_value = None
    mock_repo.create_user.return_value = User(
        id=1,
        username="validuser",
        email="validuser@example.com"
    )

    mock_jwt_service = MagicMock()
    mock_jwt_service.hash_password.return_value = "hashed_password"
    mock_jwt_service.create_access_token.return_value = "jwt.token.here"

    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True,
        normalized_email="validuser@example.com",
        errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    user_dto = UserCreateDTO(
        username="validuser",
        email="validuser@example.com",
        password="strongpassword"  # > 6 caractères
    )
    user, token = await auth_usecase.register_user(user_dto)

    assert user.username == "validuser"
    assert token == "jwt.token.here"
    mock_repo.create_user.assert_awaited_once()
    mock_jwt_service.hash_password.assert_called_once_with("strongpassword")
    
@pytest.mark.asyncio
async def test_register_fails_with_short_password():
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None
    mock_repo.find_by_username.return_value = None
    mock_jwt_service = MagicMock()
    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True, normalized_email="valid@example.com", errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    logger.info("Test => Inscription échec => mot de passe trop court")

    with pytest.raises(ValueError) as exc_info:
        user_dto = UserCreateDTO(
            username="validuser",
            email="valid@example.com",
            password="123"  # Mot de passe trop court
        )
        await auth_usecase.register_user(user_dto)
    assert "mot de passe" in str(exc_info.value)


@pytest.mark.asyncio
async def test_register_fails_with_short_username():
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None
    mock_repo.find_by_username.return_value = None
    mock_jwt_service = MagicMock()
    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True, normalized_email="valid@example.com", errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    logger.info("Test => Inscription échec => username trop court")

    with pytest.raises(ValueError) as exc_info:
        user_dto = UserCreateDTO(
            username="ab",  # trop court
            email="valid@example.com",
            password="securepwd"
        )
        await auth_usecase.register_user(user_dto)
    assert "nom d'utilisateur" in str(exc_info.value)


@pytest.mark.asyncio
async def test_register_fails_with_existing_email():
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = User(id=2, username="someone", email="used@example.com")
    mock_repo.find_by_username.return_value = None
    mock_jwt_service = MagicMock()
    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True, normalized_email="used@example.com", errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    logger.info("Test => Inscription échec => email déjà utilisé")

    with pytest.raises(ValueError) as exc_info:
        user_dto = UserCreateDTO(
            username="newuser",
            email="used@example.com",
            password="securepassword"
        )
        await auth_usecase.register_user(user_dto)
    assert "email existe déjà" in str(exc_info.value)

@pytest.mark.asyncio
async def test_register_fails_with_existing_username():
    logger.info("Test effectué => Inscription échec => username déjà utilisé")

    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None
    mock_repo.find_by_username.return_value = User(id=3, username="takenusername", email="someone@example.com")
    mock_jwt_service = MagicMock()
    mock_email_validator = MagicMock()
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=True,
        normalized_email="valid@example.com",
        errors=[]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    with pytest.raises(ValueError) as exc_info:
        user_dto = UserCreateDTO(
            username="takenusername",
            email="new@example.com",
            password="securepassword"
        )
        await auth_usecase.register_user(user_dto)
    assert "nom d'utilisateur est déjà pris" in str(exc_info.value)



@pytest.mark.asyncio
async def test_register_fails_with_invalid_email():
    logger.info("Test => Inscription échec => email invalide")

    mock_repo = AsyncMock()
    mock_jwt_service = MagicMock()
    mock_email_validator = MagicMock()
    # On simule un email invalide
    mock_email_validator.validate.return_value = MagicMock(
        is_valid=False,
        normalized_email=None,
        errors=["email non valide"]
    )

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service,
        email_validation_level="standard"
    )
    auth_usecase.email_validator = mock_email_validator

    with pytest.raises(ValueError) as exc_info:
        user_dto = UserCreateDTO(
            username="validuser",
            email="invalid-email",
            password="securepassword"
        )
        await auth_usecase.register_user(user_dto)
    assert "value is not a valid email address" in str(exc_info.value)

@pytest.mark.asyncio
async def test_login_user_success():
    logger.info("Test => Connexion succès utilisateur")

    user = User(id=1, username="johndoe", email="john@example.com")
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = user
    mock_repo.get_password_hash.return_value = "hashed_pwd"

    mock_jwt_service = MagicMock()
    mock_jwt_service.verify_password.return_value = True
    mock_jwt_service.create_access_token.return_value = "fake.jwt.token"

    mock_email_validator = MagicMock()
    mock_email_validator.validate_basic.return_value = True

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service
    )
    auth_usecase.email_validator = mock_email_validator

    login_dto = UserLoginDTO(
        email="john@example.com",
        password="correct_password"
    )
    returned_user, token = await auth_usecase.login_user(login_dto)

    assert returned_user == user
    assert token == "fake.jwt.token"
    mock_jwt_service.verify_password.assert_called_once_with("correct_password", "hashed_pwd")


@pytest.mark.asyncio
async def test_login_user_fails_with_wrong_password():
    logger.info("Test => Connexion échec => mot de passe incorrect")

    user = User(id=1, username="johndoe", email="john@example.com")
    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = user
    mock_repo.get_password_hash.return_value = "hashed_pwd"

    mock_jwt_service = MagicMock()
    mock_jwt_service.verify_password.return_value = False

    mock_email_validator = MagicMock()
    mock_email_validator.validate_basic.return_value = True

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service
    )
    auth_usecase.email_validator = mock_email_validator

    with pytest.raises(ValueError) as exc_info:
        login_dto = UserLoginDTO(
            email="john@example.com",
            password="wrong_password"
        )
        await auth_usecase.login_user(login_dto)
    assert "Email ou mot de passe incorrect" in str(exc_info.value)


@pytest.mark.asyncio
async def test_login_user_fails_with_nonexistent_user():
    logger.info("Test => Connexion échec => utilisateur non trouvé")

    mock_repo = AsyncMock()
    mock_repo.find_by_email.return_value = None

    mock_jwt_service = MagicMock()

    mock_email_validator = MagicMock()
    mock_email_validator.validate_basic.return_value = True

    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service
    )
    auth_usecase.email_validator = mock_email_validator

    with pytest.raises(ValueError) as exc_info:
        login_dto = UserLoginDTO(
            email="unknown@example.com",
            password="any_password"
        )
        await auth_usecase.login_user(login_dto)
    assert "Email ou mot de passe incorrect" in str(exc_info.value)


def test_verify_token_success():
    logger.info("Test => Vérification token succès : token valide retourne infos utilisateur")

    mock_jwt_service = MagicMock()
    expected_result = {
        "user_id": 1,
        "username": "johndoe",
        "email": "john@example.com"
    }
    mock_jwt_service.get_user_from_token.return_value = expected_result

    mock_repo = AsyncMock()
    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service
    )

    token = "valid.jwt.token"
    result = auth_usecase.verify_token(token)

    mock_jwt_service.get_user_from_token.assert_called_once_with(token)
    assert result is not None
    assert result["user_id"] == 1
    assert result["username"] == "johndoe"
    assert result["email"] == "john@example.com"


def test_verify_token_invalid():
    logger.info("Test => Vérification token échec : token invalide retourne None")

    mock_jwt_service = MagicMock()
    mock_jwt_service.get_user_from_token.return_value = None

    mock_repo = AsyncMock()
    auth_usecase = AuthUseCase(
        user_repository=mock_repo,
        jwt_service=mock_jwt_service
    )

    token = "invalid.jwt.token"
    result = auth_usecase.verify_token(token)

    mock_jwt_service.get_user_from_token.assert_called_once_with(token)
    assert result is None