// src/services/quiz.ts
import { buildApiUrl } from "../config/api";
import AsyncStorage from '@react-native-async-storage/async-storage'; // modif Hamid: Ajout pour authentification

export type QuizResponse = {
  quiz_id: string;
  category: string;
  difficulty: string;
  total_questions: number;
  questions: Array<{
    id: number;
    question: string;
    description: string | null;
    answers: {
      answer_a: string | null;
      answer_b: string | null;
      answer_c: string | null;
      answer_d: string | null;
      answer_e: string | null;
      answer_f: string | null;
    };
    multiple_correct_answers: "true" | "false";
    correct_answers: Record<string, "true" | "false">;
    explanation: string | null;
    tags: Array<{ name: string }>;
    category: string;
    difficulty: string;
  }>;
  status: string; // "started"
};

// modif Hamid: NOUVEAU - Interface pour les résultats finaux
export interface QuizFinalResult {
  category: string;
  difficulty: string;
  correct_answers: number;
  total_questions: number;
  time_taken_seconds: number;
}

// modif Hamid: NOUVEAU - Helper pour les headers authentifiés
async function getAuthHeaders() {
  const token = await AsyncStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` }),
  };
}

// modif Hamid: NOUVEAU - Helper pour récupérer l'utilisateur actuel
async function getCurrentUser() {
  const userString = await AsyncStorage.getItem('user');
  if (!userString) throw new Error('Utilisateur non connecté');
  return JSON.parse(userString);
}

export async function getQuiz(params?: { category?: string; difficulty?: string }) {
  const category = params?.category ?? "Linux";
  const difficulty = params?.difficulty ?? "Easy";
  const url = buildApiUrl(`/quiz?category=${encodeURIComponent(category)}&difficulty=${encodeURIComponent(difficulty)}`);

  const res = await fetch(url, { headers: { Accept: "application/json" } });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status} ${text}`);
  }
  return res.json() as Promise<QuizResponse>;
}

export async function submitAnswer(
  quizId: string,
  questionIndex: number,                 // index 0-based
  userAnswer: "A" | "B" | "C" | "D" | "E" | "F"
) {
  const url = buildApiUrl(`/quiz/${encodeURIComponent(quizId)}/answer`);
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify({
      question_id: questionIndex,
      user_answer: userAnswer,
    }),
  });

  const text = await res.text().catch(() => "");
  if (!res.ok) throw new Error(`Submit error ${res.status}: ${text || res.statusText}`);
  return text ? JSON.parse(text) : null;
}

// modif Hamid: NOUVEAU - Fonction pour soumettre les résultats finaux
export async function submitQuizResults(results: QuizFinalResult) {
  console.log('🔍 submitQuizResults() appelée avec:', results); // modif Hamid: Debug log
  
  const headers = await getAuthHeaders();
  console.log('🔍 submitQuizResults() - Headers:', headers); // modif Hamid: Debug log
  
  // modif Hamid: Récupération automatique du user_id
  const currentUser = await getCurrentUser();
  console.log('🔍 submitQuizResults() - Current user:', currentUser); // modif Hamid: Debug log
  
  const url = buildApiUrl('/user-attempts');
  console.log('🔍 submitQuizResults() - URL:', url); // modif Hamid: Debug log
  
  // TODO: Il faut récupérer les IDs category et difficulty depuis le backend
  // Pour l'instant on utilise des valeurs par défaut
  const payload = {
    user_id: currentUser.id, // modif Hamid: CORRIGÉ - Ajout du user_id manquant
    category_id: 1, // À corriger : mapper depuis results.category
    difficulty_id: 1, // À corriger : mapper depuis results.difficulty  
    correct_answers: results.correct_answers,
    time_taken_seconds: results.time_taken_seconds,
  };

  console.log('🔍 submitQuizResults() - Payload:', payload); // modif Hamid: Debug log

  const res = await fetch(url, {
    method: 'POST',
    headers,
    body: JSON.stringify(payload),
  });

  console.log('🔍 submitQuizResults() - Response status:', res.status); // modif Hamid: Debug log

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    console.error('🔍 submitQuizResults() - Error response:', text); // modif Hamid: Debug log
    throw new Error(`Submit results error ${res.status}: ${text || res.statusText}`);
  }

  const result = await res.json();
  console.log('🔍 submitQuizResults() - Success result:', result); // modif Hamid: Debug log
  return result;
}