from pydantic import BaseModel
from typing import Optional

class CreateQuizRequest(BaseModel):
    category: str
    difficulty: Optional[str] = "Easy"

class SubmitAnswerRequest(BaseModel):
    question_id: int
    user_answer: str 