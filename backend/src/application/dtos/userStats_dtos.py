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
    username: str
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
    elo_rating: float

    class Config:
        """Configuration du modèle avec exemple pour la documentation"""
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "username": "john_doe",
                "category": {
                    "id": 1,
                    "name": "Linux",
                    "source": "quizapi",
                    "external_id": 123,
                    "user_attemps_nb": 5
                },
                "difficulty": {
                    "id": 1,
                    "name": "Easy",
                    "xp_factor": 0.8,
                    "user_attemps_nb": 3
                },
                "total_quizzes": 5,
                "total_questions": 75,
                "total_correct_answers": 60,
                "total_xp": 1200.0,
                "level_name": "Intermédiaire",
                "ratio_correct_answers": 80.0,
                "performance_rating": "Bon",
                "average_time_per_question": 45.5,
                "average_time_per_quiz": 682.5,
                "elo_rating": 1520.5
            }
        }
    
    