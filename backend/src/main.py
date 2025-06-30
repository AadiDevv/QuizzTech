# main.py (Clean Architecture - Point d'entrée)
from fastapi import FastAPI, Depends
from infrastructure.database_config import init_db, close_db
from contextlib import asynccontextmanager

# Injection de dépendances - Clean Architecture - QUIZ
from infrastructure.repositories.external.quizapi_repository import QuizExternalApiRepository
from application.usecases.quiz_usecase import QuizUseCase
from presentation.controllers.quiz_controller import QuizController
from presentation.schemas.request_models import SubmitAnswerRequest

# Injection de dépendances - Clean Architecture - AUTHENTIFICATION JWT
from infrastructure.repositories.database.user_repository import UserRepository
from infrastructure.auth.jwt_service import JWTService
from application.usecases.auth_usecase import AuthUseCase
from presentation.controllers.auth_controller import AuthController
from presentation.schemas.request_models import RegisterRequest, LoginRequest, UserFromToken
from presentation.middleware.auth_middleware import create_auth_dependency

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
    lifespan=lifespan
)

# Construction des dépendances selon l'architecture hexagonale

# QUIZ - Construction des dépendances
quiz_repository = QuizExternalApiRepository()  # Infrastructure
quiz_usecase = QuizUseCase(quiz_repository)    # Application  
quiz_controller = QuizController(quiz_usecase) # Presentation

# AUTHENTIFICATION JWT - Construction des dépendances  
user_repository = UserRepository()                                              # Infrastructure
jwt_service = JWTService()                                                      # Infrastructure - Sécurité
auth_usecase = AuthUseCase(user_repository, jwt_service, "standard")           # Application - Validation email standard
auth_controller = AuthController(auth_usecase)                                 # Presentation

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
        "authentication": "JWT Bearer Token required for protected routes"
    }

@app.post("/users/register")
async def register_user(request: RegisterRequest):
    """Endpoint pour l'inscription d'un nouvel utilisateur"""
    return await auth_controller.register(request)

@app.post("/users/login")
async def login_user(request: LoginRequest):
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
            "username": current_user.username
        }
    }

@app.get("/users/protected-test")
async def protected_test(current_user: UserFromToken = Depends(get_current_user)):
    """
    Endpoint de test pour vérifier l'authentification JWT
    """
    return {
        "message": f"Bonjour {current_user.username}, vous êtes authentifié !",
        "user_id": current_user.user_id,
        "token_valid": True
    } 