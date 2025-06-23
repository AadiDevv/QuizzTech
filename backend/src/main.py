# main.py (Clean Architecture - Point d'entrée)
from fastapi import FastAPI
from infrastructure.database import init_db, close_db
from contextlib import asynccontextmanager
# Injection de dépendances - Clean Architecture
from infrastructure.repositories.quiz_external_api_repository import QuizExternalApiRepository
from application.usecases.quiz_usecase import QuizUseCase
from presentation.controllers.quiz_controller import QuizController
from presentation.schemas.request_models import CreateQuizRequest, SubmitAnswerRequest

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Cycle de vie DB"""
    await init_db()
    yield
    await close_db()

app = FastAPI(
    title="Quiz API",
    lifespan=lifespan
)

# Construction des dépendances selon l'architecture hexagonale
quiz_repository = QuizExternalApiRepository()  # Infrastructure
quiz_usecase = QuizUseCase(quiz_repository)    # Application  
quiz_controller = QuizController(quiz_usecase) # Presentation

@app.get("/quiz")
async def create_quiz_endpoint(category: str = "Linux", difficulty: str = "Easy"):
    """Endpoint pour créer un nouveau quiz"""
    request = CreateQuizRequest(category=category, difficulty=difficulty)
    return await quiz_controller.create_quiz(request)

@app.post("/quiz/{quiz_id}/answer")
async def submit_answer_endpoint(quiz_id: str, request: SubmitAnswerRequest):
    """Endpoint pour soumettre une réponse à une question"""
    return await quiz_controller.submit_answer(quiz_id, request) 