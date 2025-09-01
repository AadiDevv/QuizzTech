// src/screens/QuizScreen.tsx
import React, { useState, useEffect, useMemo } from 'react';
import { ScrollView, Text, View, TouchableOpacity } from 'react-native';
import { getQuiz, submitQuizResults, QuizResponse, QuizFinalResult } from '../services/quizService';
import { Ionicons } from '@expo/vector-icons';
import { theme } from "../styles/theme";
import { styles } from "../styles/styles";

export default function QuizScreen({ route, navigation }: any) {
  const { category: routeCategory, difficulty: routeDifficulty } = route.params || {};
  const [category, setCategory] = useState(routeCategory);
  const [difficulty, setDifficulty] = useState(routeDifficulty);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [quiz, setQuiz] = useState<QuizResponse | null>(null);

  const [questionIndex, setQuestionIndex] = useState(0);
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [answered, setAnswered] = useState(false);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [score, setScore] = useState(0);

  // Chrono
  const [startTime, setStartTime] = useState<Date | null>(null);
  const [endTime, setEndTime] = useState<Date | null>(null);
  const [isQuizFinished, setIsQuizFinished] = useState(false);
  const [now, setNow] = useState<Date>(new Date());
  const [timerId, setTimerId] = useState<any>(null);

  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    setTimerId(t);
    return () => clearInterval(t);
  }, []);

  const elapsedSec = startTime
    ? Math.floor(((endTime ?? now).getTime() - startTime.getTime()) / 1000)
    : 0;

  const fmt = (s: number) =>
    `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;

  const currentQuestion = useMemo(
    () => (quiz ? quiz.questions[questionIndex] : null),
    [quiz, questionIndex]
  );

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const data = await getQuiz({ category, difficulty });
      setQuiz(data);
      setQuestionIndex(0);
      setSelectedKey(null);
      setAnswered(false);
      setIsCorrect(null);
      setScore(0);
      setStartTime(new Date());
      setEndTime(null);
      setIsQuizFinished(false);

      setNow(new Date());
      if (timerId) clearInterval(timerId);
      const t = setInterval(() => setNow(new Date()), 1000);
      setTimerId(t);
    } catch (e: any) {
      setError(e?.message ?? "Erreur");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    const p = route?.params || {};
    if (p.category) setCategory(p.category);
    if (p.difficulty) setDifficulty(p.difficulty);
  }, [route?.params]);

  useEffect(() => { load(); }, [category, difficulty]);

  function handleValidate() {
    if (!quiz || !currentQuestion || !selectedKey) return;

    const correctKey = `${selectedKey}_correct` as keyof typeof currentQuestion.correct_answers;
    const isCorrectAnswer = currentQuestion.correct_answers?.[correctKey] === "true";

    setAnswered(true);
    setIsCorrect(isCorrectAnswer);

    if (isCorrectAnswer) setScore((s) => s + 1);

    const total = quiz.questions.length;
    if (questionIndex === total - 1) {
      finishQuiz();
    }
  }

  async function finishQuiz() {
    if (!quiz || !startTime || isQuizFinished) return;
    try {
      const end = new Date();
      setEndTime(end);
      if (timerId) clearInterval(timerId);

      const timeTakenSeconds = Math.floor((end.getTime() - startTime.getTime()) / 1000);

      const results: QuizFinalResult = {
        category: quiz.category,
        difficulty: quiz.difficulty,
        correct_answers: score,
        total_questions: quiz.questions.length,
        time_taken_seconds: timeTakenSeconds,
      };

      await submitQuizResults(results);
      setIsQuizFinished(true);
    } catch (e: any) {
      setError('Erreur lors de la sauvegarde des résultats');
    }
  }

  const handleQuitDirect = () => {
    if (startTime && questionIndex > 0) {
      finishQuiz().finally(() => navigation.navigate('Home'));
    } else {
      navigation.navigate('Home');
    }
  };

  function handleNext() {
    if (!quiz) return;
    const total = quiz.questions.length;
    if (questionIndex < total - 1) {
      setQuestionIndex((i) => i + 1);
      setSelectedKey(null);
      setAnswered(false);
      setIsCorrect(null);
    }
  }

  const total = quiz?.questions.length ?? 0;
  const isLast = questionIndex === total - 1;

  return (
    <ScrollView contentContainerStyle={styles.container}>
      <TouchableOpacity style={styles.closeButton} onPress={handleQuitDirect}>
        <Ionicons name="close" size={28} color="#555" />
      </TouchableOpacity>

      {loading ? (
        <Text>Chargement du quiz...</Text>
      ) : error ? (
        <View>
          <Text style={{ color: theme.colors.danger, marginBottom: 8 }}>
            Erreur: {error}
          </Text>
          <TouchableOpacity style={styles.buttonAuth} onPress={load}>
            <Text style={styles.buttonText}>Réessayer</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <View>
          <Text style={[styles.title, { textAlign: "center" }]}>
            Quiz {category} - {difficulty}
          </Text>

          <View style={{ 
            height: 10, 
            backgroundColor: "#ddd", 
            borderRadius: 5, 
            overflow: "hidden", 
            marginVertical: 10 
          }}>
            <View style={{ 
              height: "100%", 
              width: `${((questionIndex + 1) / total) * 100}%`, 
              backgroundColor: theme.colors.primary 
            }} />
          </View>

          <View style={styles.quizInfoContainer}>
            <Text style={styles.quizInfoText}>
              Question {questionIndex + 1}/{total}
            </Text>
            <Text style={styles.quizInfoScore}>
              Score: {score}
            </Text>
            <View style={styles.quizInfoTimer}>
              <Ionicons name="time-outline" size={14} color={theme.colors.primary} />
              <Text style={styles.quizInfoTimerText}>{fmt(elapsedSec)}</Text>
            </View>
          </View>

          {currentQuestion ? (
            <View>
              <Text style={[styles.subtitle, { fontSize: 20, fontWeight: "bold" }]}>
                {currentQuestion.question}
              </Text>

              {Object.entries(currentQuestion.answers)
                .filter(([key, label]) => label != null)
                .map(([key, label]) => {
                  const isSelected = selectedKey === key;
                  const isSelectedAndWrong = answered && isSelected && !isCorrect;
                  const correctKey = `${key}_correct` as keyof typeof currentQuestion.correct_answers;
                  const isCorrectByQuestion = answered && currentQuestion.correct_answers?.[correctKey] === "true";

                  return (
                    <TouchableOpacity
                      key={key}
                      style={[
                        {
                          padding: 14,
                          borderRadius: 12,
                          marginVertical: 6,
                          backgroundColor: isSelected ? "#e3f2fd" : "white",
                          shadowColor: "#000",
                          shadowOpacity: 0.1,
                          shadowRadius: 4,
                          shadowOffset: { width: 0, height: 2 },
                          elevation: 3,
                          borderWidth: (isSelectedAndWrong || isCorrectByQuestion) ? 2 : 1,
                          borderColor: isSelectedAndWrong
                            ? theme.colors.danger
                            : isCorrectByQuestion
                              ? theme.colors.success
                              : isSelected
                                ? theme.colors.primary
                                : "#ccc",
                        },
                      ]}
                      onPress={() => !answered && setSelectedKey(key)}
                      disabled={answered}
                    >
                      <Text style={{ fontSize: 20, fontWeight: "400" }}>{label}</Text>
                    </TouchableOpacity>
                  );
                })}

              {!answered ? (
                <TouchableOpacity
                  style={[styles.buttonAuth, !selectedKey && styles.buttonDisabled]}
                  onPress={handleValidate}
                  disabled={!selectedKey}
                >
                  <Text style={styles.buttonText}>Valider</Text>
                </TouchableOpacity>
              ) : (
                <View style={{ marginTop: 10 }}>
                  <Text
                    style={{
                      marginBottom: 6,
                      color: isCorrect ? theme.colors.success : theme.colors.danger,
                      fontWeight: "600",
                    }}
                  >
                    {isCorrect
                      ? "✅ Bonne réponse !"
                      : "❌ Mauvaise réponse."}
                  </Text>
                  <Text style={{ fontSize: 16, marginBottom: 25}}>{currentQuestion.explanation}</Text>
                  {!isLast && (
                    <TouchableOpacity style={styles.buttonAuth} onPress={handleNext}>
                      <Text style={styles.buttonText}>Question suivante</Text>
                    </TouchableOpacity>
                  )}
                </View>
              )}

              {isLast && answered && (
                <View style={{ marginTop: 12 }}>
                  <Text style={styles.subtitle}>
                    Quiz terminé ! Score: {score}/{total}
                    {isQuizFinished ? " ✅ Sauvegardé" : ""}
                  </Text>
                  <TouchableOpacity style={styles.buttonAuth} onPress={load}>
                    <Text style={styles.buttonText}>Nouveau quiz</Text>
                  </TouchableOpacity>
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
