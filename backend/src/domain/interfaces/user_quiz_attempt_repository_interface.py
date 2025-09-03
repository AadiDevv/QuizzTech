from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.user import UserQuizAttempt
from application.dtos.common import DeleteResult


class IUserQuizAttemptRepository(ABC):
    #   Create
    @abstractmethod
    async def create_user_quiz_attempt(
        self, quiz_attempt: UserQuizAttempt
    ) -> UserQuizAttempt:
        """Récupère tous les essais de quiz"""
        pass

    #   Read
    @abstractmethod
    async def find(self, **filters) -> List[UserQuizAttempt]:
        """Récupère tous les essais de quiz"""
        pass

    #   Update
    @abstractmethod
    async def update_user_quiz_attempt(
        self, user_quiz_attempt: UserQuizAttempt
    ) -> UserQuizAttempt:
        """Met à jour un essai de quiz"""
        pass

    #   Delete
    @abstractmethod
    async def delete_user_quiz_attempts(self, attempt_ids: List[int]) -> DeleteResult:
        """Supprime une liste d'essais de quiz par leurs IDs"""
        pass
