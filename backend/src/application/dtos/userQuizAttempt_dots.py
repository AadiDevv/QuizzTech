from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class UserQuizAttemptCreateDTO(BaseModel):
    user_id: int
    category_id: int
    difficulty_id: int
    correct_answers: int
    time_taken_seconds: float
    xp_earned: float
    attempted_at: Optional[datetime] = None


class UserQuizAttemptResponseDTO(BaseModel):
    id: int
    user_id: int
    category_id: int
    difficulty_id: int
    correct_answers: int
    time_taken_seconds: float
    xp_earned: float
    attempted_at: datetime
