# main.py (Clean Architecture complète)
from fastapi import FastAPI, HTTPException
from app.services.quiz_service import QuizService
from app.infrastructure.quiz_api_service import QuizApiService

app = FastAPI()

# Injection de dépendance - Clean Architecture
quiz_api_service = QuizApiService()
quiz_service = QuizService(quiz_api_service)

@app.get("/quiz")
async def create_quiz(category: str = "Linux", difficulty: str = "Easy"):
    try:
        # Couche métier qui utilise l'infrastructure
        quiz_data = await quiz_service.create_quiz(category, difficulty)
        return quiz_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")

@app.post("/quiz/{quiz_id}/answer")
async def submit_answer(quiz_id: str, question_id: int, user_answer: str):
    """
    Endpoint pour soumettre une réponse à une question
    """
    try:
        result = await quiz_service.submit_answer(quiz_id, question_id, user_answer)
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")