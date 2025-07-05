from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.user import UserQuizAttempt

class IUserQuizAttemptRepository(ABC):
    @abstractmethod
    async def find_all(self) -> List[UserQuizAttempt]:
        """Récupère tous les essais de quiz"""
        pass
    
    @abstractmethod