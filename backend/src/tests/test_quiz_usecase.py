"""
Tests du QuizUseCase
Couverture complète des méthodes de gestion des quiz
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import uuid

from application.usecases.quiz_usecase import QuizUseCase


@pytest.mark.unit
class TestQuizUseCase:
    """Tests du use case de gestion des quiz"""

    @pytest.fixture
    def mock_quiz_repository(self):
        """Repository de quiz mocké"""
        repo = AsyncMock()
        repo.fetch_questions = AsyncMock()
        return repo

    @pytest.fixture
    def quiz_usecase(self, mock_quiz_repository):
        """Use case de quiz avec repository mocké"""
        return QuizUseCase(mock_quiz_repository)

    @pytest.fixture
    def sample_questions(self):
        """Questions de test standard"""
        return [
            {
                "id": 1,
                "question": "Qu'est-ce que Python ?",
                "answers": {
                    "answer_a": "Un langage de programmation",
                    "answer_b": "Un serpent",
                    "answer_c": "Un éditeur de texte",
                    "answer_d": "Un système d'exploitation"
                },
                "correct_answers": {
                    "answer_a_correct": "true",
                    "answer_b_correct": "false",
                    "answer_c_correct": "false",
                    "answer_d_correct": "false"
                },
                "explanation": "Python est un langage de programmation"
            },
            {
                "id": 2,
                "question": "Quel est le symbole de commentaire en Python ?",
                "answers": {
                    "answer_a": "//",
                    "answer_b": "#",
                    "answer_c": "/*",
                    "answer_d": "--"
                },
                "correct_answers": {
                    "answer_a_correct": "false",
                    "answer_b_correct": "true",
                    "answer_c_correct": "false",
                    "answer_d_correct": "false"
                },
                "explanation": "Le symbole # est utilisé pour les commentaires"
            }
        ]

    @pytest.mark.asyncio
    async def test_create_quiz_success(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de création de quiz réussie"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions

        # Act
        result = await quiz_usecase.create_quiz(category, difficulty)

        # Assert
        assert result["category"] == category
        assert result["difficulty"] == difficulty
        assert result["total_questions"] == 2
        assert result["questions"] == sample_questions
        assert result["status"] == "started"
        assert "quiz_id" in result
        
        # Vérifier que le quiz est stocké en session
        quiz_id = result["quiz_id"]
        assert quiz_id in quiz_usecase.quiz_sessions
        assert quiz_usecase.quiz_sessions[quiz_id]["status"] == "in_progress"
        
        mock_quiz_repository.fetch_questions.assert_awaited_once_with(
            category=category, difficulty=difficulty, limit=15, is_tag=True
        )

    @pytest.mark.asyncio
    async def test_create_quiz_invalid_category(self, quiz_usecase):
        """Test de création de quiz avec catégorie invalide"""
        # Arrange
        invalid_category = "InvalidCategory"
        difficulty = "Easy"

        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.create_quiz(invalid_category, difficulty)
        
        assert "Catégorie non supportée" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_create_quiz_invalid_difficulty(self, quiz_usecase):
        """Test de création de quiz avec difficulté invalide"""
        # Arrange
        category = "Python"
        invalid_difficulty = "InvalidDifficulty"

        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.create_quiz(category, invalid_difficulty)
        
        assert "Difficulté non supportée" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_answer_correct(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse correcte"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act - Soumettre une réponse correcte (A pour la première question)
        result = await quiz_usecase.submit_answer(quiz_id, 0, "A")

        # Assert
        assert result["quiz_id"] == quiz_id
        assert result["question_id"] == 0
        assert result["user_answer"] == "A"
        assert result["user_answer_text"] == "Un langage de programmation"
        assert result["is_correct"] is True
        assert result["correct_answer"] == "A"
        assert result["correct_answer_text"] == "Un langage de programmation"
        assert "Bonne réponse" in result["feedback"]

    @pytest.mark.asyncio
    async def test_submit_answer_incorrect(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse incorrecte"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act - Soumettre une réponse incorrecte (B pour la première question)
        result = await quiz_usecase.submit_answer(quiz_id, 0, "B")

        # Assert
        assert result["quiz_id"] == quiz_id
        assert result["question_id"] == 0
        assert result["user_answer"] == "B"
        assert result["user_answer_text"] == "Un serpent"
        assert result["is_correct"] is False
        assert result["correct_answer"] == "A"
        assert result["correct_answer_text"] == "Un langage de programmation"
        assert "Mauvaise réponse" in result["feedback"]

    @pytest.mark.asyncio
    async def test_submit_answer_quiz_not_found(self, quiz_usecase):
        """Test de soumission de réponse avec quiz inexistant"""
        # Arrange
        invalid_quiz_id = "invalid-quiz-id"

        # Act & Assert
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.submit_answer(invalid_quiz_id, 0, "A")
        
        assert "Quiz non trouvé" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_answer_invalid_question(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse avec question invalide"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act & Assert - Question inexistante
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.submit_answer(quiz_id, 999, "A")
        
        assert "Question invalide" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_answer_invalid_format(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse avec format invalide"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act & Assert - Format de réponse invalide
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.submit_answer(quiz_id, 0, "X")
        
        assert "Réponse invalide" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_answer_nonexistent_option(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse avec option inexistante"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act & Assert - Option E n'existe pas dans cette question
        with pytest.raises(ValueError) as exc_info:
            await quiz_usecase.submit_answer(quiz_id, 0, "E")
        
        assert "La réponse E n'existe pas" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_submit_answer_case_insensitive(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de réponse insensible à la casse"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act - Utiliser minuscule
        result = await quiz_usecase.submit_answer(quiz_id, 0, "a")

        # Assert
        assert result["user_answer"] == "A"  # Doit être converti en majuscule
        assert result["is_correct"] is True

    @pytest.mark.asyncio
    async def test_multiple_answers_same_quiz(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de soumission de plusieurs réponses pour le même quiz"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions
        
        # Créer un quiz
        quiz_result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = quiz_result["quiz_id"]
        
        # Act - Soumettre deux réponses
        result1 = await quiz_usecase.submit_answer(quiz_id, 0, "A")
        result2 = await quiz_usecase.submit_answer(quiz_id, 1, "B")

        # Assert
        assert result1["question_id"] == 0
        assert result2["question_id"] == 1
        assert result1["is_correct"] is True
        assert result2["is_correct"] is True
        
        # Vérifier que les réponses sont stockées
        quiz_session = quiz_usecase.quiz_sessions[quiz_id]
        assert len(quiz_session["answers"]) == 2
        assert quiz_session["answers"][0]["question_id"] == 0
        assert quiz_session["answers"][1]["question_id"] == 1

    @pytest.mark.asyncio
    async def test_quiz_session_storage(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test du stockage des sessions de quiz"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions

        # Act
        result = await quiz_usecase.create_quiz(category, difficulty)
        quiz_id = result["quiz_id"]

        # Assert
        assert quiz_id in quiz_usecase.quiz_sessions
        session = quiz_usecase.quiz_sessions[quiz_id]
        assert session["quiz_id"] == quiz_id
        assert session["category"] == category
        assert session["difficulty"] == difficulty
        assert session["total_questions"] == 2
        assert session["questions"] == sample_questions
        assert session["answers"] == []
        assert session["status"] == "in_progress"

    @pytest.mark.asyncio
    async def test_quiz_constants_validation(self, quiz_usecase):
        """Test de validation des constantes de quiz"""
        # Assert
        assert hasattr(quiz_usecase, 'valid_categories')
        assert hasattr(quiz_usecase, 'valid_difficulties')
        assert hasattr(quiz_usecase, 'questions_per_quiz')
        assert quiz_usecase.questions_per_quiz == 15

    @pytest.mark.asyncio
    async def test_quiz_id_uniqueness(self, quiz_usecase, mock_quiz_repository, sample_questions):
        """Test de l'unicité des IDs de quiz"""
        # Arrange
        category = "Python"
        difficulty = "Easy"
        mock_quiz_repository.fetch_questions.return_value = sample_questions

        # Act - Créer deux quiz
        result1 = await quiz_usecase.create_quiz(category, difficulty)
        result2 = await quiz_usecase.create_quiz(category, difficulty)

        # Assert
        assert result1["quiz_id"] != result2["quiz_id"]
        assert result1["quiz_id"] in quiz_usecase.quiz_sessions
        assert result2["quiz_id"] in quiz_usecase.quiz_sessions
