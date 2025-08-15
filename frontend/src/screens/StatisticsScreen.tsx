import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { styles } from '../styles/styles';
import { theme } from '../styles/theme';
import { statsService } from '../services/statsService';
import { StatCard } from '../components/StatCard';
import { UserStats } from '../types';

interface StatisticsScreenProps {
  onBack?: () => void;
}

export default function StatisticsScreen({ onBack }: StatisticsScreenProps) {
  const [globalStats, setGlobalStats] = useState<UserStats | null>(null);
  const [allStats, setAllStats] = useState<UserStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [showDetails, setShowDetails] = useState(false);

  // Chargement initial - Stats globales uniquement
  useEffect(() => {
    loadGlobalStats();
  }, []);

  const loadGlobalStats = async () => {
    try {
      setLoading(true);
      
      // 🧪 DONNÉES DE TEST EN DUR (à enlever plus tard)
      const testStats: UserStats = {
        user_id: 1,
        username: "hamid",
        category: null,
        difficulty: null,
        total_quizzes: 8,
        total_questions: 120,
        total_correct_answers: 96,
        total_xp: 1500.0,
        level_name: "Intermédiaire",
        ratio_correct_answers: 80.0,
        performance_rating: "Bon",
        average_time_per_question: 35.5,
        average_time_per_quiz: 450.0
      };
      
      // Pour tester avec de vraies données, décommente cette ligne :
      // const stats = await statsService.getGlobalStats();
      
      setGlobalStats(testStats); // Utilise les données de test
      
    } catch (error) {
      Alert.alert('Erreur', 'Impossible de charger les statistiques');
    } finally {
      setLoading(false);
    }
  };

  // Lazy loading - Toutes les stats (déclenché par l'utilisateur)
  const loadAllStats = async () => {
    try {
      setLoadingDetails(true);
      
      // 🧪 DONNÉES DE TEST DÉTAILLÉES
      const testDetailedStats: UserStats[] = [
        {
          user_id: 1,
          username: "hamid",
          category: { id: 1, name: "JavaScript", source: "custom", user_attemps_nb: 3 },
          difficulty: { id: 1, name: "Facile", xp_factor: 1.0, user_attemps_nb: 3 },
          total_quizzes: 3,
          total_questions: 45,
          total_correct_answers: 40,
          total_xp: 450.0,
          level_name: "Débutant",
          ratio_correct_answers: 88.9,
          performance_rating: "Excellent",
          average_time_per_question: 30.0,
          average_time_per_quiz: 400.0
        },
        {
          user_id: 1,
          username: "hamid",
          category: { id: 2, name: "Python", source: "custom", user_attemps_nb: 2 },
          difficulty: { id: 2, name: "Moyen", xp_factor: 1.5, user_attemps_nb: 2 },
          total_quizzes: 2,
          total_questions: 30,
          total_correct_answers: 20,
          total_xp: 600.0,
          level_name: "Intermédiaire",
          ratio_correct_answers: 66.7,
          performance_rating: "Moyen",
          average_time_per_question: 45.0,
          average_time_per_quiz: 500.0
        }
      ];
      
      // Pour tester avec de vraies données, décommente cette ligne :
      // const stats = await statsService.getAllStats();
      
      setAllStats(testDetailedStats);
      setShowDetails(true);
    } catch (error) {
      Alert.alert('Erreur', 'Impossible de charger les détails');
    } finally {
      setLoadingDetails(false);
    }
  };

  const getPerformanceColor = (rating: string) => {
    switch (rating) {
      case 'Excellent': return theme.colors.success;
      case 'Bon': return theme.colors.primary;
      case 'Moyen': return '#f39c12';
      case 'À améliorer': return theme.colors.danger;
      default: return theme.colors.textSecondary;
    }
  };

  const formatTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);
    return `${minutes}m ${remainingSeconds}s`;
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
        <Text style={{ marginTop: 10, color: theme.colors.textSecondary }}>
          Chargement de vos statistiques...
        </Text>
      </View>
    );
  }

  if (!globalStats) {
    return (
      <View style={styles.center}>
        <Ionicons name="bar-chart-outline" size={64} color={theme.colors.textSecondary} />
        <Text style={styles.title}>Aucune statistique</Text>
        <Text style={styles.subtitle}>Complétez votre premier quiz pour voir vos stats !</Text>
      </View>
    );
  }

  return (
    <ScrollView style={{ flex: 1, backgroundColor: theme.colors.background, padding: theme.spacing.md }}>
      {/* Header avec bouton retour */}
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: theme.spacing.md }}>
        {onBack && (
          <TouchableOpacity onPress={onBack} style={{ marginRight: theme.spacing.md }}>
            <Ionicons name="arrow-back" size={24} color={theme.colors.text} />
          </TouchableOpacity>
        )}
        <Text style={[styles.titleAuth, { flex: 1, textAlign: onBack ? 'left' : 'center' }]}>📊 Mes Statistiques</Text>
      </View>
      
      {/* Stats globales */}
      <View style={{ marginBottom: theme.spacing.lg }}>
        <Text style={{ fontSize: 18, fontWeight: 'bold', marginBottom: theme.spacing.md, color: theme.colors.text }}>
          Vue d'ensemble
        </Text>
        
        <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
          <View style={{ flex: 1, marginRight: theme.spacing.xs }}>
            <StatCard icon="trophy-outline" title="Quiz complétés" value={globalStats.total_quizzes} />
          </View>
          <View style={{ flex: 1, marginLeft: theme.spacing.xs }}>
            <StatCard icon="help-circle-outline" title="Questions répondues" value={globalStats.total_questions} />
          </View>
        </View>

        <StatCard 
          icon="checkmark-circle-outline" 
          title="Taux de réussite" 
          value={`${globalStats.ratio_correct_answers.toFixed(1)}%`}
          subtitle={`${globalStats.total_correct_answers}/${globalStats.total_questions} bonnes réponses`}
          color={getPerformanceColor(globalStats.performance_rating)}
        />

        <StatCard 
          icon="flash-outline" 
          title="Performance" 
          value={globalStats.performance_rating}
          subtitle={`Niveau: ${globalStats.level_name}`}
          color={getPerformanceColor(globalStats.performance_rating)}
        />

        <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
          <View style={{ flex: 1, marginRight: theme.spacing.xs }}>
            <StatCard 
              icon="time-outline" 
              title="Temps moyen/quiz" 
              value={formatTime(globalStats.average_time_per_quiz)} 
            />
          </View>
          <View style={{ flex: 1, marginLeft: theme.spacing.xs }}>
            <StatCard icon="star-outline" title="XP total" value={Math.floor(globalStats.total_xp)} />
          </View>
        </View>
      </View>

      {/* Bouton pour charger les détails */}
      {!showDetails && (
        <TouchableOpacity 
          style={[styles.buttonAuth, loadingDetails && styles.buttonDisabled]}
          onPress={loadAllStats}
          disabled={loadingDetails}
        >
          {loadingDetails ? (
            <ActivityIndicator color={theme.colors.background} />
          ) : (
            <>
              <Ionicons name="chevron-down-outline" size={20} color={theme.colors.background} style={{ marginRight: 8 }} />
              <Text style={styles.buttonText}>Voir par catégorie</Text>
            </>
          )}
        </TouchableOpacity>
      )}

      {/* Stats détaillées par catégorie */}
      {showDetails && allStats.length > 0 && (
        <View style={{ marginTop: theme.spacing.lg }}>
          <Text style={{ fontSize: 18, fontWeight: 'bold', marginBottom: theme.spacing.md, color: theme.colors.text }}>
            Détails par catégorie
          </Text>
          
          {allStats
            .filter(stat => stat.category !== null) // Filtrer les stats globales
            .map((stat, index) => (
              <View key={index} style={{ marginBottom: theme.spacing.md }}>
                <Text style={{ fontSize: 16, fontWeight: 'bold', marginBottom: theme.spacing.sm, color: theme.colors.text }}>
                  {stat.category?.name} {stat.difficulty && `(${stat.difficulty.name})`}
                </Text>
                
                <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
                  <View style={{ flex: 1, marginRight: theme.spacing.xs }}>
                    <StatCard 
                      icon="trophy-outline" 
                      title="Quiz" 
                      value={stat.total_quizzes} 
                    />
                  </View>
                  <View style={{ flex: 1, marginLeft: theme.spacing.xs }}>
                    <StatCard 
                      icon="checkmark-circle-outline" 
                      title="Réussite" 
                      value={`${stat.ratio_correct_answers.toFixed(1)}%`}
                      color={getPerformanceColor(stat.performance_rating)}
                    />
                  </View>
                </View>
              </View>
          ))}
        </View>
      )}
    </ScrollView>
  );
} 