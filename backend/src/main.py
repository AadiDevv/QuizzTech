# region IMPORTS
# main.py (Clean Architecture - Point d'entrée)
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import List, Optional
import os
import shutil
import asyncio
from pathlib import Path
from datetime import datetime

# =============================================================================
# INFRASTRUCTURE LAYER - Database & External Services
# =============================================================================
from infrastructure.database_config import init_db, close_db
from infrastructure.auth.jwt_service import JWTService

# Repositories - External
from infrastructure.repositories.external.quizapi_repository import QuizExternalApiRepository

# Repositories - Database
from infrastructure.repositories.database.user_repository import UserRepository
from infrastructure.repositories.database.category_repository import TypeRepository
from infrastructure.repositories.database.level_repository import LevelRepository
from infrastructure.repositories.database.user_stats_repository import UserStatsRepository
from infrastructure.repositories.database.user_quiz_attempt_repository import UserQuizAttemptRepository

# =============================================================================
# APPLICATION LAYER - Use Cases & DTOs
# =============================================================================
# Use Cases
from application.usecases.quiz_usecase import QuizUseCase
from application.usecases.types_usecase import TypeUseCase
from application.usecases.auth_usecase import AuthUseCase
from application.usecases.userStats_usecase import UserStatsUseCase
from application.usecases.userAttempt_usecase import UserAttemptUseCase

# DTOs
from application.dtos.user_dtos import (
    UserCreateDTO,
    UserLoginDTO,
    UserFromToken,
    SubmitAnswerRequest,
    UserReadDTO,
    UserUpdateDTO,
)
from application.dtos.types_dtos import CategoryCreateDTO, DifficultyCreateDTO
from application.dtos.userQuizAttempt_dots import (
    UserQuizAttemptCreateDTO,
    UserQuizAttemptResponseDTO,
)
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO
from application.dtos.userStats_dtos import UserStatsResponseDTO

# Schemas Pydantic pour documentation Swagger
from presentation.schemas.delete_schemas import DeleteStatsResponse, DeleteCategoriesRequest, DeleteDifficultiesRequest

# =============================================================================
# PRESENTATION LAYER - Controllers & Middleware
# =============================================================================
from presentation.controllers.quiz_controller import QuizController
from presentation.controllers.type_controller import TypeController
from presentation.controllers.auth_controller import AuthController
from presentation.controllers.user_attempt_controller import UserAttemptController
from presentation.controllers.user_stats_controller import UserStatsController
from presentation.middleware.auth_middleware import create_auth_dependency
# endregion

# region SERVICES
from infrastructure.services.constants_sync_service import constants_sync_service
# endregion

# region Gen contexte
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cycle de vie DB"""
    await init_db()
    
    # Pré-chargement optionnel du cache des niveaux (améliore la première requête)
    # await level_repository.get_all_levels()  # ← Décommentez pour pré-charger
    
    # 🚀 Démarrage de la synchronisation des constantes
    try:
        # Démarrer la synchronisation périodique en arrière-plan
        asyncio.create_task(constants_sync_service.start_periodic_sync())
        print("✅ Service de synchronisation des constantes démarré")
    except Exception as e:
        print(f"⚠️ Erreur lors du démarrage du service de synchronisation: {e}")
    
    yield
    await close_db()



app = FastAPI(
    title="Quiz API",
    description="API de quiz avec système d'authentification JWT",
    version="2.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 🌍 Autorise TOUTES les origines (parfait pour dev)
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)



# Créer le dossier pour les images de profil
UPLOAD_DIR = Path("uploads/profile_images")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Servir les fichiers statiques
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
# endregion

# region Dependency Injection

# INFRASTRUCTURE LAYER - Repositories (sans dépendances d'abord)
quiz_repository = QuizExternalApiRepository()
user_repository = UserRepository()
type_repository = TypeRepository()
level_repository = LevelRepository()
quiz_attempt_repository = UserQuizAttemptRepository()
jwt_service = JWTService()

# INFRASTRUCTURE LAYER - Repositories (avec dépendances)
user_stats_repository = UserStatsRepository(level_repository)

# APPLICATION LAYER - Use Cases
quiz_usecase = QuizUseCase(quiz_repository)
types_usecase = TypeUseCase(type_repository)
auth_usecase = AuthUseCase(user_repository, jwt_service, "standard")
user_stats_usecase = UserStatsUseCase(user_stats_repository, level_repository)
user_attempt_usecase = UserAttemptUseCase(
    quiz_attempt_repo=quiz_attempt_repository,
    user_stats_repo=user_stats_repository,
    user_repo=user_repository,
    type_repo=type_repository,
    level_repo=level_repository,
    user_stats_usecase=user_stats_usecase,
)

# PRESENTATION LAYER - Controllers
quiz_controller = QuizController(quiz_usecase)
types_controller = TypeController(types_usecase)
auth_controller = AuthController(auth_usecase)
user_attempt_controller = UserAttemptController(user_attempt_usecase)
user_stats_controller = UserStatsController(user_stats_usecase)
# endregion
# MIDDLEWARE - Authentication
get_current_user, get_current_user_optional, get_current_admin = create_auth_dependency(jwt_service)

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


@app.get("/health")
async def health_check():
    """Endpoint de health check pour Railway"""
    return {
        "status": "healthy",
        "message": "Quiz API is running",
        "version": "2.0.0",
        "timestamp": "2024-01-01T00:00:00Z"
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


@app.get("/types/categories", response_model=List[CategoryResponseDTO])
async def get_categories(user: Optional[int] = None):
    """Liste des catégories de quiz
    - Sans user_id → liste simple
    - Avec user_id → liste + nombre de tentatives par catégorie
    """
    return await types_controller.get_categories(user)


@app.get("/types/difficulties", response_model=List[DifficultyResponseDTO])
async def get_difficulties(user: Optional[int] = None):
    """Liste des difficultés de quiz
    - Sans user_id → liste simple
    - Avec user_id → liste + nombre de tentatives par difficulté
    """
    return await types_controller.get_difficulties(user)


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


@app.post("/users/profile-image")
async def upload_profile_image(
    file: UploadFile = File(...),
    current_user: UserFromToken = Depends(get_current_user)
):
    """
    Upload d'une image de profil pour l'utilisateur connecté
    Formats acceptés: JPG, PNG, WEBP
    Taille max: 5MB
    """
    # Vérifications du fichier
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Le fichier doit être une image")
    
    allowed_types = ['image/jpeg', 'image/png', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Format d'image non supporté (JPG, PNG, WEBP uniquement)")
    
    # Limite de taille (5MB)
    max_size = 5 * 1024 * 1024  # 5MB
    if file.size and file.size > max_size:
        raise HTTPException(status_code=400, detail="L'image est trop volumineuse (max 5MB)")
    
    try:
        # Générer un nom unique pour l'image
        file_extension = file.content_type.split('/')[-1]
        if file_extension == 'jpeg':
            file_extension = 'jpg'
            
        filename = f"profile_{current_user.user_id}_{int(datetime.now().timestamp())}.{file_extension}"
        file_path = UPLOAD_DIR / filename
        
        # Supprimer l'ancienne image de profil s'il y en a une
        for old_file in UPLOAD_DIR.glob(f"profile_{current_user.user_id}_*"):
            if old_file != file_path:
                old_file.unlink(missing_ok=True)
        
        # Sauvegarder le nouveau fichier
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Construire l'URL publique
        image_url = f"/uploads/profile_images/{filename}"
        
        return {
            "message": "Image de profil uploadée avec succès",
            "image_url": image_url,
            "filename": filename
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'upload: {str(e)}")


@app.get("/users/profile-image")
async def get_profile_image(current_user: UserFromToken = Depends(get_current_user)):
    """
    Récupère l'URL de l'image de profil de l'utilisateur connecté
    """
    # Chercher l'image de profil de l'utilisateur
    user_images = list(UPLOAD_DIR.glob(f"profile_{current_user.user_id}_*"))
    
    if not user_images:
        return {"image_url": None, "message": "Aucune image de profil"}
    
    # Prendre la plus récente (par nom de fichier)
    latest_image = max(user_images, key=lambda x: x.stat().st_mtime)
    image_url = f"/uploads/profile_images/{latest_image.name}"
    
    return {
        "image_url": image_url,
        "filename": latest_image.name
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

# =============================================================================
# ROUTES USER STATS (Authentification JWT requise)
# =============================================================================

@app.get("/users/stats", response_model=Optional[UserStatsResponseDTO], response_model_exclude_none=True)
async def get_user_stats(
    category_id: Optional[int] = None,
    difficulty_id: Optional[int] = None,
    current_user: UserFromToken = Depends(get_current_user)
) -> Optional[UserStatsResponseDTO]:
    """
    Statistiques d'un utilisateur avec filtres optionnels
    - Sans filtre → stats globales
    - Avec category_id → stats pour une catégorie
    - Avec difficulty_id → stats pour une difficulté
    - Avec les deux → stats spécifiques
    Retourne None si aucune statistique n'existe pour les filtres donnés
    """
    return await user_stats_controller.get_user_stats(
        current_user.user_id,
        category_id=category_id,
        difficulty_id=difficulty_id
    )

@app.get("/users/stats/all", response_model=List[UserStatsResponseDTO])
async def get_all_user_stats(
    current_user: UserFromToken = Depends(get_current_user)
) -> List[UserStatsResponseDTO]:
    """
    Toutes les statistiques d'un utilisateur
    Retourne un tableau avec :
    - Stats globales
    - Stats par catégorie
    - Stats par difficulté
    - Stats spécifiques (catégorie + difficulté)
    """
    return await user_stats_controller.get_all_user_stats(current_user.user_id)

@app.delete("/users/{user_id}/stats", response_model=DeleteStatsResponse)
async def delete_user_stats(
    user_id: int,
    current_admin: UserFromToken = Depends(get_current_admin),  # ✅ Middleware admin
    category_id: Optional[int] = None,
    difficulty_id: Optional[int] = None,
) -> dict:
    """
    Supprime les statistiques d'un utilisateur avec filtres optionnels
    
    🔒 **ROUTE ADMIN UNIQUEMENT**
    
    Paramètres :
    - **user_id** (path) : ID de l'utilisateur ciblé
    - **category_id** (optionnel) : ID de la catégorie pour filtrer
    - **difficulty_id** (optionnel) : ID de la difficulté pour filtrer
    
    Cas d'utilisation :
    - Sans filtre → supprime **TOUTES** les statistiques de l'utilisateur
    - Avec category_id → supprime les stats de cette catégorie
    - Avec difficulty_id → supprime les stats de cette difficulté
    - Avec les deux → supprime les stats spécifiques à cette combinaison
    
    ⚠️ **Attention** : Cette action est irréversible !
    """
    # Plus besoin de vérifier is_admin, c'est fait par le middleware
    return await user_stats_controller.delete_user_stats(
        user_id,
        category_id=category_id,
        difficulty_id=difficulty_id
    )

# =============================================================================
# ROUTES USER MANAGEMENT (Authentification JWT requise)
# =============================================================================

@app.put("/users/profile", response_model=UserReadDTO)
async def update_user_profile(
    update_dto: UserUpdateDTO,
    current_user: UserFromToken = Depends(get_current_user)
) -> UserReadDTO:
    """
    Met à jour le profil de l'utilisateur connecté
    
    **Requête** : Nouveau username et/ou email
    **Réponse** : Utilisateur mis à jour
    
    ⚠️ **Validation** : 
    - Username doit être unique
    - Email doit être unique et valide
    - Username doit contenir au moins 3 caractères alphanumériques
    """
    return await auth_controller.update_profile(current_user.user_id, update_dto)

@app.delete("/users/{user_id}", response_model=DeleteStatsResponse)
async def delete_user(
    current_user: UserFromToken = Depends(get_current_user)
) -> dict:
    """
    Supprime un utilisateur par son ID
    
    ⚠️ **Attention** : Cette action est irréversible !
    ⚠️ **Sécurité** : Seuls les utilisateurs peuvent se supprimer eux même ou être admin
    """

    return await auth_controller.delete_user(current_user.user_id)

@app.delete("/admin/users/{user_id}", response_model=DeleteStatsResponse)
async def admin_delete_user(
    user_id: int,
    current_admin: UserFromToken = Depends(get_current_admin)
) -> dict:
    """
    Supprime n'importe quel utilisateur (ADMIN UNIQUEMENT)
    
    🔒 **ROUTE ADMIN UNIQUEMENT**
    
    ⚠️ **Attention** : Cette action est irréversible !
    """
    return await auth_controller.delete_user(user_id)

# =============================================================================
# ROUTES TYPES MANAGEMENT (Authentification JWT requise)
# =============================================================================

@app.delete("/admin/types/categories", response_model=DeleteStatsResponse)
async def delete_categories(
    request: DeleteCategoriesRequest,
    current_admin: UserFromToken = Depends(get_current_admin)
) -> dict:
    """
    Supprime des catégories par leurs noms
    
    🔒 **ROUTE ADMIN UNIQUEMENT**
    
    **Requête** : Liste des noms de catégories à supprimer
    
    ⚠️ **Attention** : Cette action est irréversible !
    ⚠️ **Impact** : Toutes les données liées (quiz, statistiques, etc.) seront affectées
    """
    return await types_controller.delete_categories(request.category_names)

@app.delete("/admin/types/difficulties", response_model=DeleteStatsResponse)
async def delete_difficulties(
    request: DeleteDifficultiesRequest,
    current_admin: UserFromToken = Depends(get_current_admin)
) -> dict:
    """
    Supprime des difficultés par leurs noms
    
    🔒 **ROUTE ADMIN UNIQUEMENT**
    
    **Requête** : Liste des noms de difficultés à supprimer
    
    ⚠️ **Attention** : Cette action est irréversible !
    ⚠️ **Impact** : Toutes les données liées (quiz, statistiques, etc.) seront affectées
    """
    return await types_controller.delete_difficulties(request.difficulty_names)

@app.get("/stats", response_model=List[UserStatsResponseDTO])
async def get_stats_for_all_users():
    """
    Récupère les statistiques de tous les utilisateurs (non protégé)
    """
    return await user_stats_controller.get_stats_for_all_users()