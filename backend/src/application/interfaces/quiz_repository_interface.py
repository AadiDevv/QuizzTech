from abc import ABC, abstractmethod
from typing import List, Dict, Any


class QuizRepositoryInterface(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite
    Le use case sait qu'il peut demander des questions sans connaître l'implémentation
    """

    @abstractmethod
    async def fetch_questions(
        self, category: str, difficulty: str, limit: int
    ) -> List[Dict[str, Any]]:
        """Récupère des questions selon les critères donnés"""
        pass
