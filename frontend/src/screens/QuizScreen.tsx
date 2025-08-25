// src/screens/QuizScreen.tsx
import React, { useState, useEffect, useMemo, useContext } from 'react';
import { ScrollView, Text, View, TouchableOpacity, Button, StyleSheet } from 'react-native';
import { getQuiz, submitAnswer, submitQuizResults, QuizResponse, QuizFinalResult } from '../services/quizService'; // modif Hamid: Ajout submitQuizResults et QuizFinalResult
import { AuthContext } from "../context/AuthContext";
import { Ionicons } from '@expo/vector-icons';
import { theme } from "../styles/theme";
import { styles } from "../styles/styles";

function normalizeCorrectAnswer(v: string | null | undefined): "A"|"B"|"C"|"D"|"E"|"F"|null {
  const m = (v || "").match(/answer_([a-f])/i);
  return m ? (m[1].toUpperCase() as any) : null;
}

function keyToLetter(key: string): "A"|"B"|"C"|"D"|"E"|"F" {
  const map: Record<string, "A"|"B"|"C"|"D"|"E"|"F"> = {
    answer_a: "A", answer_b: "B", answer_c: "C", 
    answer_d: "D", answer_e: "E", answer_f: "F"
  };
  return map[key] || "A";
}

export default function QuizScreen({ route, navigation }: any) {
  const { token } = useContext(AuthContext);
  const { category: routeCategory, difficulty: routeDifficulty } = route.params || {};
  const [category, setCategory] = useState(routeCategory);
  const [difficulty, setDifficulty] = useState(routeDifficulty);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [quiz, setQuiz] = useState<QuizResponse | null>(null);

  const [questionIndex, setQuestionIndex] = useState(0);
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [answered, setAnswered] = useState(false);
  const [isCorrect, setIsCorrect] = useState<boolean | null>(null);
  const [serverCorrectLetter, setServerCorrectLetter] = useState<string | null>(null);
  const [serverFeedback, setServerFeedback] = useState<string | null>(null);
  const [score, setScore] = useState(0);
  
  // modif Hamid: NOUVEAU - Tracking du temps
  const [startTime, setStartTime] = useState<Date | null>(null);
  const [isQuizFinished, setIsQuizFinished] = useState(false);
  // adding timer
  const [now, setNow] = useState<Date>(new Date());
useEffect(() => {
  const t = setInterval(() => setNow(new Date()), 1000);
  return () => clearInterval(t);
}, []);
const elapsedSec = startTime ? Math.floor((now.getTime() - startTime.getTime()) / 1000) : 0;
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
      setServerCorrectLetter(null);
      setServerFeedback(null);
      setScore(0);
      setStartTime(new Date()); // modif Hamid: Démarrer le chrono
      setIsQuizFinished(false); // modif Hamid: Reset du flag de fin
    } catch (e: any) {
      setError(e?.message ?? "Erreur");
    } finally {
      setLoading(false);
    }
  }
  /* update category/difficulty if selected from HomePage */
  useEffect(() => {
  const p = route?.params || {};
  if (p.category) setCategory(p.category);
  if (p.difficulty) setDifficulty(p.difficulty);
}, [route?.params]);

// Refresh the quiz if another one is selected
useEffect(() => { load(); }, [category, difficulty]);


  async function handleValidate() {
    if (!quiz || !currentQuestion || !selectedKey) return;
    setIsSubmitting(true);
    setError(null);
    try {
      const letter = keyToLetter(selectedKey);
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

  // modif Hamid: NOUVEAU - Fonction pour terminer le quiz
  async function finishQuiz() {
    console.log('🔍 finishQuiz() appelée'); // modif Hamid: Debug log
    if (!quiz || !startTime || isQuizFinished) {
      console.log('🔍 finishQuiz() - Conditions non remplies:', { quiz: !!quiz, startTime: !!startTime, isQuizFinished }); // modif Hamid: Debug log
      return;
    }
    
    try {
      console.log('🔍 finishQuiz() - Calcul du temps...'); // modif Hamid: Debug log
      const endTime = new Date();
      const timeTakenSeconds = Math.floor((endTime.getTime() - startTime.getTime()) / 1000);
      
      const results: QuizFinalResult = {
        category: quiz.category,
        difficulty: quiz.difficulty,
        correct_answers: score,
        total_questions: quiz.questions.length,
        time_taken_seconds: timeTakenSeconds,
      };

      console.log('🔍 finishQuiz() - Envoi des résultats:', results); // modif Hamid: Debug log
      await submitQuizResults(results);
      setIsQuizFinished(true);
      console.log('✅ Résultats sauvegardés:', results);
    } catch (e: any) {
      console.error('❌ Erreur sauvegarde résultats:', e);
      setError('Erreur lors de la sauvegarde des résultats');
    }
  }

const handleQuitDirect = () => {
  console.log('Bouton quitter : sortie immédiate');

  // Si on a déjà commencé et qu'il y a des réponses, tenter de sauvegarder
  if (startTime && questionIndex > 0) {
    // on appelle finishQuiz puis on navigue quand c'est terminé (ou en cas d'erreur on navigue quand même)
    finishQuiz()
      .catch((e) => {
        console.log('Erreur lors de finishQuiz avant la navigation :', e);
      })
      .finally(() => {
        // Remplacez 'Home' par le nom exact de votre route d'accueil si nécessaire
         navigation.navigate('Home');
      });
  } else {
    // pas de données à sauvegarder, on retourne directement
     navigation.navigate('Home');
  }
};

  function handleNext() {
    console.log('🔍 handleNext() appelée'); // modif Hamid: Debug log
    if (!quiz) return;
    const total = quiz.questions.length;
    const isLast = questionIndex === total - 1;
    
    console.log('🔍 handleNext() - isLast:', isLast, 'questionIndex:', questionIndex, 'total:', total); // modif Hamid: Debug log
    
    if (!isLast) {
      setQuestionIndex((i) => i + 1);
      setSelectedKey(null);
      setAnswered(false);
      setIsCorrect(null);
      setServerCorrectLetter(null);
      setServerFeedback(null);
    } else {
      // modif Hamid: NOUVEAU - Sauvegarder automatiquement quand on termine la dernière question
      console.log('🔍 handleNext() - Appel de finishQuiz()'); // modif Hamid: Debug log
      finishQuiz();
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
        <Text style={styles.title}>
          Quiz {category} - {difficulty}
        </Text>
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
            <Text style={styles.subtitle}>
              {currentQuestion.question}
            </Text>

            {/* Choix de réponses */}
            {Object.entries(currentQuestion.answers)
              .filter(([key, label]) => label != null)
              .map(([key, label]) => {
                const isSelected = selectedKey === key;
                const isSelectedAndWrong = answered && isSelected && !isCorrect;

                // ✅ 1) Clé correcte dans correct_answers: "answer_a_correct", "answer_b_correct", ...
                const correctKey = `${key}_correct` as keyof typeof currentQuestion.correct_answers;
                const isCorrectByQuestion =
                  answered && currentQuestion.correct_answers?.[correctKey] === "true";

                // ✅ 2) Fallback avec la lettre renvoyée par le serveur
                const isCorrectByServer =
                  answered && serverCorrectLetter === keyToLetter(key);

                const isCorrectAnswer = isCorrectByQuestion || isCorrectByServer;

                return (
                  <TouchableOpacity
                    key={key}
                    style={[
                      styles.input, // base style visuel
                      {
                        backgroundColor: isSelected ? "#e3f2fd" : theme.colors.background,
                        borderWidth: (isSelectedAndWrong || isCorrectAnswer) ? 2 : isSelected ? 2 : 1,
                        borderColor: isSelectedAndWrong
                          ? theme.colors.danger
                          : isCorrectAnswer
                            ? theme.colors.success
                            : isSelected
                              ? theme.colors.primary
                              : "#ccc",
                      },
                    ]}
                    onPress={() => !answered && setSelectedKey(key)}
                    disabled={answered}
                  >
                    <Text>{keyToLetter(key)}. {label}</Text>
                  </TouchableOpacity>
                );
              })}

            {/* Actions */}
            {!answered ? (
              <TouchableOpacity
                style={[styles.buttonAuth, (!selectedKey || isSubmitting) && styles.buttonDisabled]}
                onPress={handleValidate}
                disabled={!selectedKey || isSubmitting}
              >
                <Text style={styles.buttonText}>
                  {isSubmitting ? "Validation..." : "Valider"}
                </Text>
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
                    : `❌ Mauvaise réponse.${serverCorrectLetter ? ` (Bonne : ${serverCorrectLetter})` : ""}`}
                </Text>
                <Text>{currentQuestion.explanation}</Text>
                {serverFeedback ? <Text style={{ marginBottom: 6 }}>{serverFeedback}</Text> : null}
                <TouchableOpacity style={styles.buttonAuth} onPress={handleNext}>
                  <Text style={styles.buttonText}>
                    {isLast ? "Terminer le quiz" : "Question suivante"}
                  </Text>
                </TouchableOpacity>
              </View>
            )}

            {/* Fin du quiz */}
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
)
};
