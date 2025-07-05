#Interface
from application.interfaces.user_quiz_attempt_repository_interface import IUserQuizAttemptRepository

#Model
from infrastructure.models.tortoise_models import UserQuizAttempt as UserQuizAttemptModel
#Entity
from domain.entities.user import UserQuizAttempt,User
#---
from typing import List, Optional
from datetime import datetime

class UserQuizAttemptRepository(IUserQuizAttemptRepository):

    async def create_user_quiz_attempt(self, quiz_attempt: UserQuizAttempt) -> UserQuizAttempt:
        quiz_attempt_model = await UserQuizAttemptModel.create(
            user=quiz_attempt.user,
            category=quiz_attempt.category,
            difficulty=quiz_attempt.difficulty,
            correct_answers=quiz_attempt.correct_answers,
            time_taken_seconds=quiz_attempt.time_taken_seconds,
            xp_earned=quiz_attempt.xp_earned,
            attempted_at=quiz_attempt.attempted_at
        )
        return UserQuizAttempt(
            id=quiz_attempt_model.id, 
            user=quiz_attempt_model.user, 
            category=quiz_attempt_model.category, 
            difficulty=quiz_attempt_model.difficulty, 
            correct_answers=quiz_attempt_model.correct_answers, 
            time_taken_seconds=quiz_attempt_model.time_taken_seconds, 
            xp_earned=quiz_attempt_model.xp_earned, 
            attempted_at=quiz_attempt_model.attempted_at
        )
    
    """
    Find all quiz attempts either by:
    - user / category / difficulty / date
    With the parameter "filters" as a dictionary of filters.
    """
    async def find(self, **filters) -> List[UserQuizAttempt]:
        quiz_attempts = await UserQuizAttemptModel.filter(**filters)
        return [
            UserQuizAttempt(
                id=qa.id,
                user=qa.user,
                category=qa.category,
                difficulty=qa.difficulty,
                correct_answers=qa.correct_answers,
                time_taken_seconds=qa.time_taken_seconds,
                xp_earned=qa.xp_earned,
                attempted_at=qa.attempted_at
            )
            for qa in quiz_attempts
        ]
      
      
      
      
      
      