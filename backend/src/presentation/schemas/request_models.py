from pydantic import BaseModel
from typing import Optional


class SubmitAnswerRequest(BaseModel):
    question_id: int
    user_answer: str 