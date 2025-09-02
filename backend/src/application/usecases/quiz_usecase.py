# application/usecases/quiz_usecase.py
import uuid
from domain.value_objects.quiz_constants import (
    QUIZ_CATEGORIES,
    QUIZ_TAGS,
    QUIZ_DIFFICULTIES,
    QUIZ_FORMAT,
)
from domain.interfaces.quiz_repository_interface import QuizRepositoryInterface


class QuizUseCase:
    def __init__(self, quiz_repository: QuizRepositoryInterface):
        self.valid_categories = QUIZ_CATEGORIES
        self.valid_tags = QUIZ_TAGS
        self.valid_difficulties = QUIZ_DIFFICULTIES
        self.questions_per_quiz = QUIZ_FORMAT["questions_per_quiz"]
        self.quiz_repository = quiz_repository  # Interface pour orchestration abstraite
        # Stockage temporaire simple en mémoire
        self.quiz_sessions: dict[str, dict] = {}

    async def create_quiz(self, category: str, difficulty: str = "Easy"):
        """
        Règle métier : Créer un quiz standard de 15 questions
        Le client demande une "catégorie" mais celle-ci peut être soit une category soit un tag dans l'API
        """
        # 1. Validation métier - vérifier que la demande du client est supportée
        if category not in self.valid_categories and category not in self.valid_tags:
            all_available = list(self.valid_categories) + list(self.valid_tags)
            raise ValueError(
                f"Catégorie non supportée. Disponibles : {all_available}"
            )

        if difficulty not in self.valid_difficulties:
            raise ValueError(
                f"Difficulté non supportée. Utilisez : {self.valid_difficulties}"
            )

        # 2. Déterminer si c'est une category ou un tag dans l'API QuizAPI.io
        is_tag = category in self.valid_tags
        
        # 3. Génération ID unique
        quiz_id = str(uuid.uuid4())

        # 4. Orchestration abstraite : demander des questions avec le bon paramètre
        questions = await self.quiz_repository.fetch_questions(
            category=category, 
            difficulty=difficulty, 
            limit=self.questions_per_quiz,
            is_tag=is_tag  # Indiquer au repository si c'est un tag ou une category
        )

        # 4. Stockage simple en mémoire
        self.quiz_sessions[quiz_id] = {
            "quiz_id": quiz_id,
            "category": category,
            "difficulty": difficulty,
            "total_questions": len(questions),
            "questions": questions,
            "answers": [],  # Pour stocker les réponses
            "status": "in_progress",
        }

        # 5. Retour avec les vraies questions
        return {
            "quiz_id": quiz_id,
            "category": category,
            "difficulty": difficulty,
            "total_questions": len(questions),
            "questions": questions,
            "status": "started",
        }

    async def submit_answer(self, quiz_id: str, question_id: int, user_answer: str):
        """
        Règle métier : Soumettre une réponse à une question
        Format: user_answer doit être "A", "B", "C", "D", "E", ou "F"
        """
        # 1. Vérifier que le quiz existe
        if quiz_id not in self.quiz_sessions:
            raise ValueError("Quiz non trouvé")

        quiz_session = self.quiz_sessions[quiz_id]
        questions = quiz_session["questions"]

        # 2. Vérifier que la question existe
        if question_id >= len(questions):
            raise ValueError("Question invalide")

        question = questions[question_id]

        # 3. Validation du format de réponse
        user_answer = user_answer.upper()  # A, B, C, D...
        if user_answer not in ["A", "B", "C", "D", "E", "F"]:
            raise ValueError("Réponse invalide. Utilisez A, B, C, D, E, ou F")

        # 4. Conversion A->answer_a, B->answer_b, etc.
        answer_key = f"answer_{user_answer.lower()}"
        correct_key = f"{answer_key}_correct"

        # 5. Vérifier si la réponse existe pour cette question
        if (
            answer_key not in question["answers"]
            or question["answers"][answer_key] is None
        ):
            raise ValueError(
                f"La réponse {user_answer} n'existe pas pour cette question"
            )

        # 6. Vérifier si c'est correct
        correct_answers = question.get("correct_answers", {})
        is_correct = correct_answers.get(correct_key) == "true"

        # 7. Récupérer le texte des réponses
        user_answer_text = question["answers"][answer_key]

        # Trouver la bonne réponse
        correct_answer_text = ""
        correct_letter = ""
        for key, value in correct_answers.items():
            if value == "true":
                answer_letter = (
                    key.replace("answer_", "").replace("_correct", "").upper()
                )
                correct_letter = answer_letter
                correct_answer_text = question["answers"][
                    f"answer_{answer_letter.lower()}"
                ]
                break

        # 8. Sauvegarder la réponse
        answer_data = {
            "question_id": question_id,
            "user_answer": user_answer,
            "user_answer_text": user_answer_text,
            "is_correct": is_correct,
        }
        quiz_session["answers"].append(answer_data)

        # 9. Retour avec feedback
        return {
            "quiz_id": quiz_id,
            "question_id": question_id,
            "user_answer": user_answer,
            "user_answer_text": user_answer_text,
            "is_correct": is_correct,
            "correct_answer": correct_letter,
            "correct_answer_text": correct_answer_text,
            "explanation": question.get("explanation", "Pas d'explication disponible"),
            "feedback": "Bonne réponse ! 🎉" if is_correct else "Mauvaise réponse 😔",
        }
