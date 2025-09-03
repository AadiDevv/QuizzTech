# infrastructure/repositories/quiz_external_api_repository.py
import httpx
import os
from typing import List, Dict, Any
from domain.interfaces.quiz_repository_interface import QuizRepositoryInterface


class QuizExternalApiRepository(QuizRepositoryInterface):
    """
    Implémentation concrète pour récupérer les questions depuis QuizAPI.io
    """

    def __init__(self):
        self.api_url = "https://quizapi.io/api/v1/questions"
        self.api_key = os.getenv("QUIZ_API_KEY")

    async def fetch_questions(
        self, category: str, difficulty: str, limit: int, is_tag: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Couche Infrastructure : Appel à l'API externe QuizAPI.io
        Gère automatiquement si la demande doit être passée comme category ou tag
        """
        if not self.api_key:
            raise ValueError(
                "QUIZ_API_KEY manquante dans les variables d'environnement"
            )

        headers = {"X-Api-Key": self.api_key}
        params: dict[str, str | int] = {
            "limit": limit,
            "difficulty": difficulty.lower(),  # L'API veut lowercase
        }
        
        # Ajouter le bon paramètre selon le type
        if is_tag:
            params["tags"] = category  # Utiliser "tags" pour les tags
        else:
            params["category"] = category  # Utiliser "category" pour les catégories

        async with httpx.AsyncClient() as client:
            response = await client.get(self.api_url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Erreur API QuizAPI.io: {response.status_code}")

        return response.json()
