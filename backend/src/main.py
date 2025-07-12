# main.py (Clean Architecture - Point d'entrée)
from fastapi import FastAPI, Depends
from infrastructure.database_config import init_db, close_db
from contextlib import asynccontextmanager

# Injection de dépendances - Clean Architecture - QUIZ
from infrastructure.repositories.external.quizapi_repository import (
    QuizExternalApiRepository,
)
from application.usecases.quiz_usecase import QuizUseCase
from presentation.controllers.quiz_controller import QuizController

# Injection de dépendances - Clean Architecture - TYPES
from infrastructure.repositories.database.category_repository import TypeRepository
from application.usecases.types_usecase import TypeUseCase
from presentation.controllers.type_controller import TypeController

# Injection de dépendances - Clean Architecture - AUTHENTIFICATION JWT
from infrastructure.repositories.database.user_repository import UserRepository
from infrastructure.auth.jwt_service import JWTService
from application.usecases.auth_usecase import AuthUseCase
from presentation.controllers.auth_controller import AuthController

# Injection de dépendances - Clean Architecture - USER ATTEMPTS
from infrastructure.repositories.database.user_quiz_attempt_repository import (
    UserQuizAttemptRepository,
)
from infrastructure.repositories.database.user_stats_repository import (
    UserStatsRepository,
)
from infrastructure.repositories.database.level_repository import LevelRepository
from application.usecases.userAttempt_usecase import UserAttemptUseCase
from presentation.controllers.user_attempt_controller import UserAttemptController

# DTOs
from application.dtos.user_dtos import (
    UserCreateDTO,
    UserLoginDTO,
    UserFromToken,
    SubmitAnswerRequest,
)
from application.dtos.types_dtos import CategoryCreateDTO, DifficultyCreateDTO
from application.dtos.userQuizAttempt_dots import (
    UserQuizAttemptCreateDTO,
    UserQuizAttemptResponseDTO,
)
from presentation.middleware.auth_middleware import create_auth_dependency

# Type hints
from typing import List, Optional


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cycle de vie DB"""
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Quiz API",
    description="API de quiz avec système d'authentification JWT",
    version="2.0.0",
    lifespan=lifespan,
)

# Construction des dépendances selon l'architecture hexagonale

# QUIZ - Construction des dépendances
quiz_repository = QuizExternalApiRepository()  # Infrastructure
quiz_usecase = QuizUseCase(quiz_repository)  # Application
quiz_controller = QuizController(quiz_usecase)  # Presentation

# TYPES - Construction des dépendances
type_repository = TypeRepository()  # Infrastructure
types_usecase = TypeUseCase(type_repository)  # Application
types_controller = TypeController(types_usecase)  # Presentation

# AUTHENTIFICATION JWT - Construction des dépendances
user_repository = UserRepository()  # Infrastructure
jwt_service = JWTService()  # Infrastructure - Sécurité
auth_usecase = AuthUseCase(
    user_repository, jwt_service, "standard"
)  # Application - Validation email standard
auth_controller = AuthController(auth_usecase)  # Presentation

# USER ATTEMPTS - Construction des dépendances
quiz_attempt_repository = UserQuizAttemptRepository()  # Infrastructure
level_repository = LevelRepository()  # Infrastructure
user_stats_repository = UserStatsRepository(level_repository)  # Infrastructure
user_attempt_usecase = UserAttemptUseCase(
    quiz_attempt_repo=quiz_attempt_repository,
    user_stats_repo=user_stats_repository,
    user_repo=user_repository,
    type_repo=type_repository,
    level_repo=level_repository,
)  # Application
user_attempt_controller = UserAttemptController(user_attempt_usecase)  # Presentation

# MIDDLEWARE D'AUTHENTIFICATION - Création des dépendances
get_current_user, get_current_user_optional = create_auth_dependency(jwt_service)

# =============================================================================
# ROUTES PUBLIQUES (Sans authentification)
# =============================================================================


@app.get("/")
async def root():
    """Endpoint racine - Information sur l'API"""
    return {
        "message": "Quiz API avec authentification JWT",
        "version": "2.0.0",
        "docs": "/docs",
        "authentication": "JWT Bearer Token required for protected routes",
    }


@app.post("/users/register")
async def register_user(request: UserCreateDTO):
    """Endpoint pour l'inscription d'un nouvel utilisateur"""
    return await auth_controller.register(request)


@app.post("/users/login")
async def login_user(request: UserLoginDTO):
    """Endpoint pour la connexion d'un utilisateur"""
    return await auth_controller.login(request)


# =============================================================================
# ROUTES QUIZ (Publiques pour l'instant)
# =============================================================================


@app.get("/quiz")
async def get_quiz(category: str = "Linux", difficulty: str = "Easy"):
    """Endpoint pour créer un nouveau quiz"""
    return await quiz_controller.create_quiz(category, difficulty)


@app.post("/quiz/{quiz_id}/answer")
async def submit_answer_endpoint(quiz_id: str, request: SubmitAnswerRequest):
    """Endpoint pour soumettre une réponse à une question"""
    return await quiz_controller.submit_answer(quiz_id, request)


# =============================================================================
# ROUTES TYPES (Publiques pour l'instant)
# =============================================================================


@app.get("/types/categories")
async def get_categories():
    return await types_controller.get_categories()


@app.get("/types/difficulties")
async def get_difficulties():
    return await types_controller.get_difficulties()


# @app.post("/types/categories")
# async def create_category(dto: CategoryCreateDTO):
#     return await types_controller.create_category(dto)
# -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
# /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py


# @app.post("/types/difficulties")
# async def create_difficulty(dto: DifficultyCreateDTO):
#     return await types_controller.create_difficulty(dto)
# -> Route utilisable lorsque on aura implémenté la possiblité de créé des quiz personnalisés par l'utilisateur
# /!\ Si utilisble -> supprimé le file domain/value_objects/quiz_constants.py


# =============================================================================
# ROUTES PROTÉGÉES (Authentification JWT requise)
# =============================================================================


@app.get("/users/profile")
async def get_user_profile(current_user: UserFromToken = Depends(get_current_user)):
    """
    Endpoint protégé pour récupérer le profil utilisateur
    Nécessite un token JWT valide
    """
    return {
        "message": "Profil utilisateur récupéré avec succès",
        "user": {
            "user_id": current_user.user_id,
            "email": current_user.email,
            "username": current_user.username,
        },
    }


@app.get("/users/protected-test")
async def protected_test(current_user: UserFromToken = Depends(get_current_user)):
    """
    Endpoint de test pour vérifier l'authentification JWT
    """
    return {
        "message": f"Bonjour {current_user.username}, vous êtes authentifié !",
        "user_id": current_user.user_id,
        "token_valid": True,
    }


# =============================================================================
# ROUTES USER ATTEMPTS (Authentification JWT requise)
# =============================================================================


@app.post("/user-attempts")
async def create_user_attempt(
    dto: UserQuizAttemptCreateDTO,
    total_questions: int = 15,
    current_user: UserFromToken = Depends(get_current_user),
) -> UserQuizAttemptResponseDTO:
    """
    Endpoint pour créer une nouvelle tentative de quiz
    L'utilisateur doit être authentifié
    """
    # Vérifier que l'utilisateur crée une tentative pour lui-même
    if dto.user_id != current_user.user_id:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez créer des tentatives que pour votre propre compte",
        )

    return await user_attempt_controller.create_user_attempt(dto, total_questions)


@app.get("/user-attempts/my-attempts")
async def get_my_attempts(
    category_id: Optional[int] = None,
    current_user: UserFromToken = Depends(get_current_user),
) -> List[UserQuizAttemptResponseDTO]:
    """
    Endpoint pour récupérer les tentatives de l'utilisateur connecté
    Filtre optionnel par catégorie
    """
    return await user_attempt_controller.get_user_attempts(
        current_user.user_id, category_id
    )
