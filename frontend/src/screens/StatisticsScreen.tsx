import React, { useState, useEffect } from 'react';
import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { styles } from '../styles/styles';
import { theme } from '../styles/theme';
import { statsService } from '../services/statsService';
import { StatCard } from '../components/StatCard';
import { UserStats } from '../types';

interface StatisticsScreenProps {
  onBack: () => void; // modif Hamid: Rendu obligatoire car toujours fourni
  forceRefresh?: boolean; // modif Hamid: NOUVEAU - Force le rafraîchissement
}

export default function StatisticsScreen({ onBack, forceRefresh = false }: StatisticsScreenProps) {
  const [globalStats, setGlobalStats] = useState<UserStats | null>(null);
  const [allStats, setAllStats] = useState<UserStats[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0); // modif Hamid: NOUVEAU - Key pour forcer le refresh

  useEffect(() => {
    loadGlobalStats();
  }, [refreshKey]); // modif Hamid: Déclencher le refresh quand refreshKey change

  // modif Hamid: NOUVEAU - Effect pour forcer le refresh depuis l'extérieur
  useEffect(() => {
    if (forceRefresh) {
      refresh();
    }
  }, [forceRefresh]);

  // modif Hamid: NOUVEAU - Écouter les notifications de mise à jour des stats
  useEffect(() => {
    const unsubscribe = statsService.onStatsUpdated(() => {
      console.log('🔄 Stats updated notification received - refreshing...');
      refresh();
    });
    
    return unsubscribe; // Cleanup à la destruction du composant
  }, []);

  // modif Hamid: NOUVEAU - Fonction publique pour forcer le rafraîchissement
  const refresh = () => {
    setShowDetails(false);
    setAllStats([]);
    setRefreshKey(prev => prev + 1);
  };

  const loadGlobalStats = async () => {
    try {
      setLoading(true);
      const stats = await statsService.getGlobalStats(); // modif Hamid: Suppression des mocks, activation API
      setGlobalStats(stats);
    } catch (error) {
      Alert.alert('Erreur', 'Impossible de charger les statistiques');
      console.error('Erreur stats globales:', error); // modif Hamid: Ajout logs d'erreur
    } finally {
      setLoading(false);
    }
  };

  const loadAllStats = async () => {
    try {
      setLoadingDetails(true);
      const stats = await statsService.getAllStats(); // modif Hamid: Suppression des mocks, activation API
      setAllStats(stats);
      setShowDetails(true);
    } catch (error) {
      Alert.alert('Erreur', 'Impossible de charger les détails');
      console.error('Erreur stats détaillées:', error); // modif Hamid: Ajout logs d'erreur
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
        <ActivityIndicator size="large" color={theme.colors.success} /> {/* modif Hamid: Changement couleur bleu → vert */}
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
        {/* modif Hamid: Suppression du test conditionnel onBack, toujours présent */}
        <TouchableOpacity onPress={onBack} style={{ marginRight: theme.spacing.md }}>
          <Ionicons name="arrow-back" size={24} color={theme.colors.text} />
        </TouchableOpacity>
        <View style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}>
          {/* modif Hamid: Changement de couleur bleu → vert */}
          <Ionicons name="bar-chart" size={28} color={theme.colors.success} style={{ marginRight: 10 }} />
          <Text style={[styles.titleAuth, { textAlign: 'left', marginBottom: 0 }]}>Mes Statistiques</Text>
        </View>
        {/* modif Hamid: NOUVEAU - Bouton refresh */}
        <TouchableOpacity onPress={refresh} style={{ padding: 8 }}>
          <Ionicons name="refresh-outline" size={24} color={loading ? theme.colors.textSecondary : theme.colors.success} />
        </TouchableOpacity>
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
          style={[styles.buttonAuth, { backgroundColor: theme.colors.success }, loadingDetails && styles.buttonDisabled]} // modif Hamid: Changement couleur bleu → vert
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
            .filter(stat => stat.category !== null)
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