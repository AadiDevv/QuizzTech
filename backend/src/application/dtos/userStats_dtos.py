from typing import TypedDict
from pydantic import BaseModel
from typing import Optional
from application.dtos.types_dtos import CategoryResponseDTO, DifficultyResponseDTO

class UserStatsFilter(TypedDict, total=False):
    category_id: int
    difficulty_id: int
    level_id: int


class UserStatsResponseDTO(BaseModel):
    user_id: int
    category: Optional[CategoryResponseDTO]
    difficulty: Optional[DifficultyResponseDTO]
    total_quizzes: int
    total_questions: int
    total_correct_answers: int
    total_xp: float
    level_name: str
    ratio_correct_answers: float
    performance_rating: str
    average_time_per_question: float
    average_time_per_quiz: float