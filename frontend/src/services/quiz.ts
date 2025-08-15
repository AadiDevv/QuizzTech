// src/services/quiz.ts
import { buildApiUrl } from "../config/api";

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