# presentation/controllers/user_attempt_controller.py
from fastapi import HTTPException, status
from application.usecases.userAttempt_usecase import UserAttemptUseCase
from application.dtos.userQuizAttempt_dots import UserQuizAttemptCreateDTO, UserQuizAttemptResponseDTO
from typing import List, Optional


class UserAttemptController:
    """Controller pour la gestion des tentatives de quiz utilisateur"""
    
    def __init__(self, user_attempt_usecase: UserAttemptUseCase):
        self.user_attempt_usecase = user_attempt_usecase
    
    async def create_user_attempt(self, dto: UserQuizAttemptCreateDTO, total_questions: int = 15) -> UserQuizAttemptResponseDTO:
        """
        Endpoint pour créer une nouvelle tentative de quiz
        """
        try:
            result = await self.user_attempt_usecase.create_user_attempt(dto, total_questions)
            return result
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erreur serveur lors de la création de la tentative : {str(e)}"
            )
    
    async def get_user_attempts(self, user_id: int, category_id: Optional[int] = None) -> List[UserQuizAttemptResponseDTO]:
        """
        Endpoint pour récupérer les tentatives d'un utilisateur
        """
        try:
            attempts = await self.user_attempt_usecase.get_user_attempts(user_id, category_id)
            return attempts
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erreur serveur lors de la récupération des tentatives : {str(e)}"
            )
 