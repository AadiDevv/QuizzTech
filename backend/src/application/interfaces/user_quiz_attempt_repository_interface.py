from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.user import UserQuizAttempt


class IUserQuizAttemptRepository(ABC):
    @abstractmethod
    async def create_user_quiz_attempt(
        self, quiz_attempt: UserQuizAttempt
    ) -> UserQuizAttempt:
        """Récupère tous les essais de quiz"""
        pass

    @abstractmethod
    async def find(self, **filters) -> List[UserQuizAttempt]:
        """Récupère tous les essais de quiz"""
        pass
