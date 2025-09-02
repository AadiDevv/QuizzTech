from abc import ABC, abstractmethod
from typing import List, Dict, Any


class QuizRepositoryInterface(ABC):
    """
    Interface pour informer les use cases de l'orchestration abstraite
    Le use case sait qu'il peut demander des questions sans connaître l'implémentation
    """

    @abstractmethod
    async def fetch_questions(
        self, category: str, difficulty: str, limit: int, is_tag: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Récupère des questions selon les critères donnés
        - category: la valeur demandée par le client
        - is_tag: True si category doit être passé comme tag à l'API, False comme category
        """
        pass
