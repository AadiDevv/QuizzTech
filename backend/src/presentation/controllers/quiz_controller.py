# presentation/controllers/quiz_controller.py
from fastapi import HTTPException
from application.usecases.quiz_usecase import QuizUseCase
from presentation.schemas.request_models import  SubmitAnswerRequest

class QuizController:
    def __init__(self, quiz_usecase: QuizUseCase):
        self.quiz_usecase = quiz_usecase
    #----------------------------------------------------------
    async def create_quiz(self, category: str, difficulty: str):
        """
        Endpoint pour créer un nouveau quiz
        """
        try:
            quiz_data = await self.quiz_usecase.create_quiz(
                category=category,
                difficulty=difficulty or "Easy"
            )
            return quiz_data
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur serveur: {str(e)}")
    #----------------------------------------------------------
    async def submit_answer(self, quiz_id: str, request: SubmitAnswerRequest):
        """
        Endpoint pour soumettre une réponse à une question
        """
        try:
            result = await self.quiz_usecase.submit_answer(
                quiz_id=quiz_id,
                question_id=request.question_id,
                user_answer=request.user_answer
            )
            return result
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}") 