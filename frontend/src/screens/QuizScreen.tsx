// src/screens/QuizScreen.tsx
import React, { useEffect, useMemo, useState } from "react";
import { View, Text, ActivityIndicator, TextInput, Button, ScrollView, TouchableOpacity } from "react-native";
import { getQuiz, QuizResponse } from "../services/quiz";
import { submitAnswer } from "../services/quiz";
// import { API_CONFIG } from "../config/api"; // <- plus besoin ici

function keyToLetter(k: string): "A"|"B"|"C"|"D"|"E"|"F" {
  const m = k.match(/^answer_([a-f])$/i);
  if (!m) throw new Error("Invalid answer key");
  return m[1].toUpperCase() as any;
}

// accepte "D" ou "answer_d" ou null
function normalizeCorrectAnswer(v: string | null | undefined): "A"|"B"|"C"|"D"|"E"|"F"|null {
  if (!v) return null;
  if (/^[A-F]$/.test(v)) return v as any;
  const m = v.match(/^answer_([a-f])$/i);
  return m ? (m[1].toUpperCase() as any) : null;
}

export default function QuizScreen() {
  const [category, setCategory] = useState("Linux");
  const [difficulty, setDifficulty] = useState("Easy");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [quiz, setQuiz] = useState<QuizResponse | null>(null);

  const [questionIndex, setQuestionIndex] = useState(0);     // index 0-based
  const [selectedKey, setSelectedKey] = useState<string | null>(null); // "answer_a"
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [answered, setAnswered] = useState(false);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [serverCorrectLetter, setServerCorrectLetter] = useState<string | null>(null);
  const [serverFeedback, setServerFeedback] = useState<string | null>(null);
  const [score, setScore] = useState(0);

  const currentQuestion = useMemo(
    () => (quiz ? quiz.questions[questionIndex] : null),
    [quiz, questionIndex]
  );

  async function load() {
    setLoading(true);
    setError(null);
    try {
      // console.log("➡️ Appel API sur:", API_CONFIG.baseURL); // optionnel: enlever si pas défini
      const data = await getQuiz({ category, difficulty });
      setQuiz(data);
      setQuestionIndex(0);
      setSelectedKey(null);
      setAnswered(false);
      setIsCorrect(null);
      setServerCorrectLetter(null);
      setServerFeedback(null);
      setScore(0);
    } catch (e: any) {
      setError(e?.message ?? "Erreur");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function handleValidate() {
    if (!quiz || !currentQuestion || !selectedKey) return;
    setIsSubmitting(true);
    setError(null);
    try {
      const letter = keyToLetter(selectedKey); // ex: "C"
      // IMPORTANT: on envoie l’INDEX, pas currentQuestion.id
      const resp = await submitAnswer(quiz.quiz_id, questionIndex, letter);

      setAnswered(true);
      setIsCorrect(!!resp?.is_correct);
      setServerCorrectLetter(normalizeCorrectAnswer(resp?.correct_answer));
      setServerFeedback(resp?.feedback ?? null);
      if (resp?.is_correct) setScore((s) => s + 1);
    } catch (e: any) {
      setError(e?.message ?? "Erreur soumission");
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleNext() {
    if (!quiz) return;
    const last = questionIndex >= (quiz.total_questions ?? quiz.questions.length) - 1
              || questionIndex >= quiz.questions.length - 1;
    if (!last) {
      setQuestionIndex((i) => i + 1);
      setSelectedKey(null);
      setAnswered(false);
      setIsCorrect(null);
      setServerCorrectLetter(null);
      setServerFeedback(null);
    }
  }

  const total = quiz?.questions.length ?? 0;
  const isLast = questionIndex === total - 1;
  return (
    <ScrollView contentContainerStyle={{ padding: 16 }}>
      <Text style={{ fontSize: 20, fontWeight: "bold", marginBottom: 12 }}>Quiz</Text>

      {/* filtres de départ */}
      {!quiz?.status || quiz.status !== "started" ? (
        <>
          <Text>Category</Text>
          <TextInput value={category} onChangeText={setCategory} placeholder="Linux"
            style={{ borderWidth: 1, padding: 8, borderRadius: 6, marginBottom: 8 }} autoCapitalize="none" />
          <Text>Difficulty</Text>
          <TextInput value={difficulty} onChangeText={setDifficulty} placeholder="Easy"
            style={{ borderWidth: 1, padding: 8, borderRadius: 6, marginBottom: 8 }} autoCapitalize="none" />
          <Button title="Charger" onPress={load} />
        </>
      ) : null}

      {loading && <View style={{ marginTop: 16 }}><ActivityIndicator /></View>}
      {error && <Text style={{ color: "red", marginTop: 12 }}>Erreur: {error}</Text>}

      {quiz && (
        <View style={{ marginTop: 16 }}>
          <Text>Quiz ID: {quiz.quiz_id}</Text>
          <Text>Catégorie: {quiz.category} — Difficulté: {quiz.difficulty}</Text>
          <Text>Progression: {questionIndex + 1}/{total} — Score: {score}</Text>

          {currentQuestion ? (
            <View style={{ marginTop: 12, borderWidth: 1, borderRadius: 8, padding: 12 }}>
              <Text style={{ fontWeight: "bold", marginBottom: 6 }}>{currentQuestion.question}</Text>
              {currentQuestion.description ? (
                <Text style={{ color: "#555", marginBottom: 6 }}>{currentQuestion.description}</Text>
              ) : null}

              {/* Options */}
              {Object.entries(currentQuestion.answers || {})
                .filter(([, v]) => v)
                .map(([key, label]) => {
                  const letter = keyToLetter(key);
                  const selected = selectedKey === key;
                  // coloration après réponse
                  const showColors = answered;
                  const isServerCorrect = showColors && serverCorrectLetter === letter;
                  const bg = selected
                    ? "#E3F2FD"
                    : "#FAFAFA";
                  const borderColor = showColors
                    ? isServerCorrect
                      ? "#4CAF50"
                      : selected
                      ? "#F44336"
                      : "#DDD"
                    : selected
                    ? "#2196F3"
                    : "#DDD";
                  const color = showColors
                    ? isServerCorrect
                      ? "#2E7D32"
                      : selected
                      ? "#C62828"
                      : "#222"
                    : "#222";

                  return (
                    <TouchableOpacity
                      key={key}
                      onPress={() => !answered && setSelectedKey(key)}
                      style={{
                        padding: 12,
                        borderWidth: 1,
                        borderColor,
                        borderRadius: 8,
                        marginBottom: 8,
                        backgroundColor: bg,
                      }}
                      disabled={answered}
                    >
                      <Text style={{ fontWeight: "600", color }}>
                        {letter}. {label}
                      </Text>
                    </TouchableOpacity>
                  );
                })}

              {/* Actions */}
              {!answered ? (
                <Button title={isSubmitting ? "Validation..." : "Valider"} onPress={handleValidate} disabled={!selectedKey || isSubmitting} />
              ) : (
                <View style={{ marginTop: 10 }}>
                  <Text style={{ marginBottom: 6, color: isCorrect ? "#2E7D32" : "#C62828", fontWeight: "600" }}>
                    {isCorrect ? "✅ Bonne réponse !" : "❌ Mauvaise réponse."}
                  </Text>
                  {serverFeedback ? <Text style={{ marginBottom: 6 }}>{serverFeedback}</Text> : null}
                  <Button title={isLast ? "Terminer" : "Question suivante"} onPress={handleNext} />
                </View>
              )}

              {/* Fin du quiz */}
              {isLast && answered && (
                <View style={{ marginTop: 12 }}>
                  <Text style={{ fontSize: 16 }}>Terminé ! Score: {score}/{total}</Text>
                  <View style={{ height: 8 }} />
                  <Button title="Rejouer" onPress={load} />
                </View>
              )}
            </View>
          ) : (
            <Text>Pas de question.</Text>
          )}
        </View>
      )}
    </ScrollView>
  );
}
