import React, { useState, useEffect, useContext } from 'react';
import { 
  View, 
  Text, 
  ScrollView, 
  StyleSheet, 
  TouchableOpacity,
  Image,
  ActivityIndicator
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';
import { AuthContext } from '../context/AuthContext';
import { missionsService, UserStats } from '../services/missionsService';

// Types pour les données mockées
interface Badge {
  id: number;
  name: string;
  description: string;
  isUnlocked: boolean;
  iconName: string;
}

interface QuizOfTheDay {
  title: string;
  category: string;
  categoryId: number;
  difficulty: string;
  difficultyId: number;
  duration: string;
}

function MissionsScreen() {
  const { user } = useContext(AuthContext);
  const [userStats, setUserStats] = useState<UserStats | null>(null);
  const [quizOfTheDay, setQuizOfTheDay] = useState<QuizOfTheDay | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Données mockées pour les badges (en attendant le backend)
  const mockBadges: Badge[] = [
    { id: 1, name: "First steps", description: "Premier quiz terminé", isUnlocked: true, iconName: "trophy" },
    { id: 2, name: "5 quiz finis", description: "Terminer 5 quiz", isUnlocked: true, iconName: "medal" },
    { id: 3, name: "parcours en cours", description: "Commencer un parcours", isUnlocked: true, iconName: "trending-up" },
    { id: 4, name: "First steps", description: "Premier quiz terminé", isUnlocked: true, iconName: "trophy" },
    { id: 5, name: "5 quiz finis", description: "Terminer 5 quiz", isUnlocked: true, iconName: "medal" },
    // Badges à débloquer
    { id: 6, name: "25 quiz finis", description: "Terminer 25 quiz", isUnlocked: false, iconName: "star" },
    { id: 7, name: "50 quiz finis", description: "Terminer 50 quiz", isUnlocked: false, iconName: "star" },
    { id: 8, name: "100 quiz finis", description: "Terminer 100 quiz", isUnlocked: false, iconName: "star" },
    { id: 9, name: "1 quiz créé", description: "Créer son premier quiz", isUnlocked: false, iconName: "create" },
    { id: 10, name: "5 quiz créés", description: "Créer 5 quiz", isUnlocked: false, iconName: "create" },
    { id: 11, name: "10 quiz créés", description: "Créer 10 quiz", isUnlocked: false, iconName: "create" },
  ];

  // Récupérer les données au montage du composant
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        setError(null);

        // Récupérer les stats utilisateur et le quiz du jour en parallèle
        const [stats, todayQuiz] = await Promise.all([
          missionsService.getUserStats(),
          missionsService.generateQuizOfTheDay()
        ]);

        setUserStats(stats);
        setQuizOfTheDay(todayQuiz);
      } catch (err) {
        console.error('Erreur lors du chargement des données:', err);
        setError('Impossible de charger les données. Vérifiez votre connexion.');
      } finally {
        setLoading(false);
      }
    };

    if (user) {
      fetchData();
    }
  }, [user]);

  const unlockedBadges = mockBadges.filter(badge => badge.isUnlocked);
  const lockedBadges = mockBadges.filter(badge => !badge.isUnlocked);

  const renderBadge = (badge: Badge, isLocked: boolean = false) => (
    <View key={badge.id} style={[styles.badge, isLocked && styles.badgeLocked]}>
      <View style={[styles.badgeIcon, isLocked && styles.badgeIconLocked]}>
        <Ionicons 
          name={badge.iconName as any} 
          size={24} 
          color={isLocked ? theme.colors.textSecondary : theme.colors.background} 
        />
      </View>
      <Text style={[styles.badgeText, isLocked && styles.badgeTextLocked]}>
        {badge.name}
      </Text>
    </View>
  );

  const getIconForCategory = (category: string) => {
    const categoryIcons: {[key: string]: string} = {
      'docker': 'logo-docker',
      'javascript': 'logo-javascript',
      'react': 'logo-react',
      'python': 'logo-python',
      'linux': 'terminal',
      'html': 'logo-html5',
      'php': 'code',
      'mysql': 'server',
      'default': 'help-circle'
    };
    
    return categoryIcons[category.toLowerCase()] || categoryIcons.default;
  };

  const renderQuizOfTheDay = () => {
    if (!quizOfTheDay) {
      return (
        <View style={styles.quizOfDayContainer}>
          <View style={styles.quizOfDayHeader}>
            <Ionicons name="bookmark-outline" size={20} color={theme.colors.text} />
            <Text style={styles.quizOfDayTitle}>QUIZ DU JOUR</Text>
          </View>
          <View style={styles.quizCard}>
            <Text style={styles.noQuizText}>
              Aucun quiz disponible pour aujourd'hui
            </Text>
          </View>
        </View>
      );
    }

    return (
      <View style={styles.quizOfDayContainer}>
        <View style={styles.quizOfDayHeader}>
          <Ionicons name="bookmark-outline" size={20} color={theme.colors.text} />
          <Text style={styles.quizOfDayTitle}>QUIZ DU JOUR</Text>
        </View>
        
        <View style={styles.quizCard}>
          <View style={styles.quizInfo}>
            <View style={styles.quizIcon}>
              <Ionicons 
                name={getIconForCategory(quizOfTheDay.category) as any} 
                size={32} 
                color={theme.colors.primary} 
              />
            </View>
            <View style={styles.quizDetails}>
              <Text style={styles.quizTitle}>{quizOfTheDay.title}</Text>
              <View style={styles.quizMeta}>
                <Text style={styles.quizMetaText}>{quizOfTheDay.category}</Text>
                <Text style={styles.quizMetaText}>{quizOfTheDay.duration}</Text>
                <Text style={styles.quizMetaText}>{quizOfTheDay.difficulty}</Text>
              </View>
            </View>
          </View>
          
          <TouchableOpacity 
            style={styles.startQuizButton}
            onPress={() => {
              // TODO: Naviguer vers le quiz avec les bonnes données
              console.log('Démarrer quiz:', quizOfTheDay);
            }}
          >
            <Text style={styles.startQuizButtonText}>
              COMMENCER LE QUIZ DU JOUR
            </Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
        <Text style={styles.loadingText}>Chargement de vos missions...</Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={styles.errorContainer}>
        <Ionicons name="warning-outline" size={48} color={theme.colors.danger} />
        <Text style={styles.errorText}>{error}</Text>
        <TouchableOpacity 
          style={styles.retryButton}
          onPress={() => {
            // Relancer le chargement
            const fetchData = async () => {
              try {
                setLoading(true);
                setError(null);
                const [stats, todayQuiz] = await Promise.all([
                  missionsService.getUserStats(),
                  missionsService.generateQuizOfTheDay()
                ]);
                setUserStats(stats);
                setQuizOfTheDay(todayQuiz);
              } catch (err) {
                setError('Impossible de charger les données. Vérifiez votre connexion.');
              } finally {
                setLoading(false);
              }
            };
            fetchData();
          }}
        >
          <Text style={styles.retryButtonText}>Réessayer</Text>
        </TouchableOpacity>
      </View>
    );
  }

      const renderUserStatsSection = () => {
      if (!userStats) return null;

      return (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>VOS STATISTIQUES</Text>
          <View style={styles.statsCard}>
            <View style={styles.statsRow}>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>{userStats.level_name}</Text>
                <Text style={styles.statLabel}>Niveau</Text>
              </View>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>{Math.floor(userStats.total_xp)}</Text>
                <Text style={styles.statLabel}>XP Total</Text>
              </View>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>{userStats.total_quizzes}</Text>
                <Text style={styles.statLabel}>Quiz Terminés</Text>
              </View>
            </View>
            <View style={styles.statsRow}>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>
                  {Math.round(userStats.ratio_correct_answers * 100)}%
                </Text>
                <Text style={styles.statLabel}>Taux de Réussite</Text>
              </View>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>{userStats.performance_rating}</Text>
                <Text style={styles.statLabel}>Performance</Text>
              </View>
              <View style={styles.statItem}>
                <Text style={styles.statValue}>
                  {Math.round(userStats.average_time_per_question)}s
                </Text>
                <Text style={styles.statLabel}>Temps/Question</Text>
              </View>
            </View>
          </View>
        </View>
      );
    };

    return (
      <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
        {/* Quiz du jour */}
        {renderQuizOfTheDay()}

        {/* Statistiques utilisateur */}
        {renderUserStatsSection()}

        {/* Section REWARDS */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>REWARDS</Text>
        
        {/* Badges obtenus */}
        <View style={styles.badgesSection}>
          <Text style={styles.badgesSectionTitle}>Badges obtenus</Text>
          <View style={styles.badgesGrid}>
            {unlockedBadges.map(badge => renderBadge(badge, false))}
          </View>
        </View>

        {/* Badges à débloquer */}
        <View style={styles.badgesSection}>
          <Text style={styles.badgesSectionTitle}>Badges à débloquer</Text>
          <View style={styles.badgesGrid}>
            {lockedBadges.map(badge => renderBadge(badge, true))}
          </View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: theme.colors.background,
  },
  loadingText: {
    color: theme.colors.text,
    fontSize: 16,
    marginTop: theme.spacing.md,
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: theme.colors.background,
    padding: theme.spacing.lg,
  },
  errorText: {
    color: theme.colors.danger,
    fontSize: 16,
    textAlign: 'center',
    marginVertical: theme.spacing.md,
  },
  retryButton: {
    backgroundColor: theme.colors.primary,
    paddingHorizontal: theme.spacing.lg,
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    marginTop: theme.spacing.md,
  },
  retryButtonText: {
    color: theme.colors.background,
    fontSize: 16,
    fontWeight: 'bold',
  },
  noQuizText: {
    color: theme.colors.textSecondary,
    fontSize: 16,
    textAlign: 'center',
    fontStyle: 'italic',
  },
  
  // Quiz du jour
  quizOfDayContainer: {
    padding: theme.spacing.lg,
  },
  quizOfDayHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: theme.spacing.md,
  },
  quizOfDayTitle: {
    fontSize: 14,
    fontWeight: 'bold',
    color: theme.colors.text,
    marginLeft: theme.spacing.sm,
    letterSpacing: 1,
  },
  quizCard: {
    backgroundColor: theme.colors.surface,
    borderRadius: theme.borderRadius.lg,
    padding: theme.spacing.lg,
    ...theme.shadow.web,
  },
  quizInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: theme.spacing.lg,
  },
  quizIcon: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: theme.colors.background,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: theme.spacing.md,
  },
  quizDetails: {
    flex: 1,
  },
  quizTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: theme.colors.text,
    marginBottom: theme.spacing.sm,
  },
  quizMeta: {
    flexDirection: 'row',
    gap: theme.spacing.sm,
  },
  quizMetaText: {
    fontSize: 12,
    color: theme.colors.textSecondary,
    backgroundColor: '#f0f0f0',
    paddingHorizontal: theme.spacing.sm,
    paddingVertical: 4,
    borderRadius: theme.borderRadius.sm,
  },
  startQuizButton: {
    backgroundColor: theme.colors.success,
    padding: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    alignItems: 'center',
  },
  startQuizButtonText: {
    color: theme.colors.background,
    fontSize: 14,
    fontWeight: 'bold',
    letterSpacing: 1,
  },

  // Sections
  section: {
    padding: theme.spacing.lg,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: theme.colors.text,
    marginBottom: theme.spacing.lg,
  },

  // Badges
  badgesSection: {
    marginBottom: theme.spacing.xl,
  },
  badgesSectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: theme.colors.text,
    marginBottom: theme.spacing.md,
  },
  badgesGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: theme.spacing.md,
    backgroundColor: theme.colors.surface,
    padding: theme.spacing.lg,
    borderRadius: theme.borderRadius.lg,
    ...theme.shadow.web,
  },
  badge: {
    alignItems: 'center',
    width: '30%',
  },
  badgeIcon: {
    width: 50,
    height: 50,
    borderRadius: 25,
    backgroundColor: theme.colors.text,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: theme.spacing.sm,
  },
  badgeIconLocked: {
    backgroundColor: '#e0e0e0',
  },
  badgeText: {
    fontSize: 12,
    textAlign: 'center',
    color: theme.colors.text,
    fontWeight: '500',
  },
  badgeTextLocked: {
    color: theme.colors.textSecondary,
  },
  badgeLocked: {
    opacity: 0.6,
  },

  // Statistiques utilisateur
  statsCard: {
    backgroundColor: theme.colors.surface,
    borderRadius: theme.borderRadius.lg,
    padding: theme.spacing.lg,
    ...theme.shadow.web,
  },
  statsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: theme.spacing.md,
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: theme.colors.primary,
    marginBottom: theme.spacing.xs,
  },
  statLabel: {
    fontSize: 12,
    color: theme.colors.textSecondary,
    textAlign: 'center',
    fontWeight: '500',
  },
});

export default MissionsScreen;
