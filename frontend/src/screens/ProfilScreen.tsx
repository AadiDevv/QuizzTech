// src/screens/ProfilScreen.tsx
import React, { useState, useContext } from 'react'; // ✅ Ajout de useContext
import { 
  View, 
  Text, 
  ScrollView, 
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  StatusBar,
  Platform 
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';
import StatisticsScreen from './StatisticsScreen';
import { AuthContext } from '../context/AuthContext'; // ✅ Ajout de l'import AuthContext

function ProfilScreen() {
  const [showStats, setShowStats] = useState(false);
  // ✅ Récupération des données utilisateur depuis AuthContext
  const { user } = useContext(AuthContext);

  if (showStats) {
    return <StatisticsScreen onBack={() => setShowStats(false)} />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar backgroundColor="#e8e8e8" barStyle="dark-content" />
      
      {/* Header Mobile */}
      <View style={styles.mobileHeader}>
        <Text style={styles.headerTitle}>Profil</Text>
        <TouchableOpacity style={styles.notificationButton}>
          <Ionicons name="notifications-outline" size={22} color="#333" />
        </TouchableOpacity>
      </View>

      <ScrollView 
        style={styles.scrollContainer}
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.scrollContent}
      >
        {/* Card Profil Principal */}
        <View style={styles.profileCard}>
          <View style={styles.userSection}>
            <View style={styles.avatar}>
              {/* ✅ Avatar dynamique - première lettre du username */}
              <Text style={styles.avatarLetter}>
                {user?.username?.charAt(0).toUpperCase() || 'U'}
              </Text>
            </View>
            <View style={styles.userInfo}>
              <Text style={styles.greeting}>Bonjour,</Text>
              {/* ✅ Nom utilisateur dynamique */}
              <Text style={styles.userName}>
                {user?.username || 'Utilisateur'}
              </Text>
              <Text style={styles.userTitle}>Développeuse Full Stack</Text>
            </View>
          </View>

          {/* Bouton Modifier Avatar */}
          <TouchableOpacity style={styles.editAvatarBtn}>
            <Ionicons name="camera-outline" size={14} color="#666" />
            <Text style={styles.editAvatarText}>MODIFIER L'AVATAR</Text>
          </TouchableOpacity>

          {/* Section Niveau */}
          <View style={styles.levelSection}>
            <View style={styles.levelIndicator}>
              <Text style={styles.levelNumber}>8</Text>
            </View>
            <View style={styles.progressSection}>
              <View style={styles.progressBarContainer}>
                <View style={[styles.progressBar, { width: '65%' }]} />
              </View>
              <Text style={styles.progressLabel}>150 points d'exp pour atteindre le niveau 9</Text>
            </View>
          </View>

          {/* Trois points de progression */}
          <View style={styles.dotsContainer}>
            <View style={[styles.dot, styles.activeDot]} />
            <View style={[styles.dot, styles.activeDot]} />
            <View style={styles.dot} />
          </View>

          {/* Bouton Stats */}
          <TouchableOpacity style={styles.statsButton} onPress={() => setShowStats(true)}>
            <Text style={styles.statsButtonText}>VOIR MES STATS ICI</Text>
          </TouchableOpacity>
        </View>

        {/* Card Vue d'ensemble */}
        <View style={styles.overviewCard}>
          <Text style={styles.cardTitle}>Vue d'ensemble</Text>
          
          {/* Barre de progression globale */}
          <View style={styles.globalProgressContainer}>
            <View style={[styles.globalProgressBar, { width: '95%' }]} />
          </View>
          <Text style={styles.globalProgressText}>Vos points d'exp pour atteindre le niveau 9</Text>

          {/* Statistiques en ligne */}
          <View style={styles.statsGrid}>
            <View style={styles.statBox}>
              <Text style={styles.statValue}>10</Text>
              <Text style={styles.statDescription}>Quiz finis</Text>
            </View>
            <View style={styles.statBox}>
              <Text style={styles.statValue}>95%</Text>
              <Text style={styles.statDescription}>de bonnes réponses</Text>
            </View>
            <View style={styles.statBox}>
              <Text style={styles.statValue}>3s</Text>
              <Text style={styles.statDescription}>Temps de réponse</Text>
            </View>
          </View>

          {/* Bouton Historique */}
          <TouchableOpacity style={styles.historyButton}>
            <Text style={styles.historyButtonText}>CONSULTER L'HISTORIQUE</Text>
          </TouchableOpacity>
        </View>

        {/* Card Informations */}
        <View style={styles.infoCard}>
          <Text style={styles.cardTitle}>Mes Informations</Text>
          
          <View style={styles.infoList}>
            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Pseudo: </Text>
              {/* ✅ Pseudo dynamique */}
              <Text style={styles.infoValue}>
                {user?.username || 'Non défini'}
              </Text>
            </View>

            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Adresse mail: </Text>
              {/* ✅ Email dynamique */}
              <Text style={styles.infoValue}>
                {user?.email || 'Non défini'}
              </Text>
            </View>

            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Date de naissance: </Text>
              <Text style={styles.infoValue}>26/07/1998</Text>
            </View>

            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Métier actuel ou métier visé: </Text>
              <Text style={styles.infoValue}>Développeur Web</Text>
            </View>

            {/* Section Technologies */}
            <View style={styles.techSection}>
              <Text style={styles.infoKey}>Les technos qui m'intéressent :</Text>
              
              <View style={styles.techList}>
                <View style={[styles.techPill, styles.techEasy]}>
                  <Text style={styles.techName}>React</Text>
                  <Text style={styles.techLevel}>Facile</Text>
                  <Ionicons name="checkmark-circle" size={14} color="white" />
                </View>
                
                <View style={[styles.techPill, styles.techMedium]}>
                  <Text style={styles.techName}>PHP</Text>
                  <Text style={styles.techLevel}>Moyen</Text>
                  <Ionicons name="help-circle" size={14} color="white" />
                </View>
                
                <View style={[styles.techPill, styles.techHard]}>
                  <Text style={styles.techName}>Python</Text>
                  <Text style={styles.techLevel}>Difficile</Text>
                  <Ionicons name="close-circle" size={14} color="white" />
                </View>
              </View>
            </View>
          </View>
        </View>

        {/* Espacement en bas pour la navigation */}
        <View style={styles.bottomSpacer} />
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#e8e8e8',
  },
  mobileHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 15,
    backgroundColor: '#e8e8e8',
    borderBottomWidth: 1,
    borderBottomColor: '#ddd',
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#333',
  },
  notificationButton: {
    padding: 5,
  },
  scrollContainer: {
    flex: 1,
  },
  scrollContent: {
    paddingBottom: 100, // Espace pour la tab bar
  },
  
  // Card Profil
  profileCard: {
    backgroundColor: 'white',
    marginHorizontal: 16,
    marginTop: 16,
    marginBottom: 12,
    borderRadius: 12,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  userSection: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  avatar: {
    width: 50,
    height: 50,
    borderRadius: 25,
    backgroundColor: '#333',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 16,
  },
  avatarLetter: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
  },
  userInfo: {
    flex: 1,
  },
  greeting: {
    fontSize: 16,
    color: '#333',
  },
  userName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginTop: 2,
  },
  userTitle: {
    fontSize: 13,
    color: '#666',
    marginTop: 2,
  },
  editAvatarBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  editAvatarText: {
    fontSize: 11,
    color: '#666',
    fontWeight: '600',
    marginLeft: 6,
  },
  levelSection: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  levelIndicator: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: '#f0f0f0',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  levelNumber: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#333',
  },
  progressSection: {
    flex: 1,
  },
  progressBarContainer: {
    height: 6,
    backgroundColor: '#f0f0f0',
    borderRadius: 3,
    marginBottom: 4,
  },
  progressBar: {
    height: '100%',
    backgroundColor: '#4CAF50',
    borderRadius: 3,
  },
  progressLabel: {
    fontSize: 10,
    color: '#666',
  },
  dotsContainer: {
    flexDirection: 'row',
    justifyContent: 'flex-start',
    marginBottom: 16,
    gap: 8,
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#ddd',
  },
  activeDot: {
    backgroundColor: '#333',
  },
  statsButton: {
    backgroundColor: theme.colors.success, // modif Hamid: noir → vert
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  statsButtonText: {
    color: 'white',
    fontSize: 13,
    fontWeight: '600',
  },

  // Card Vue d'ensemble
  overviewCard: {
    backgroundColor: 'white',
    marginHorizontal: 16,
    marginBottom: 12,
    borderRadius: 12,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 16,
  },
  globalProgressContainer: {
    height: 6,
    backgroundColor: '#f0f0f0',
    borderRadius: 3,
    marginBottom: 4,
  },
  globalProgressBar: {
    height: '100%',
    backgroundColor: '#4CAF50',
    borderRadius: 3,
  },
  globalProgressText: {
    fontSize: 10,
    color: '#666',
    marginBottom: 20,
  },
  statsGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  statBox: {
    alignItems: 'center',
    flex: 1,
  },
  statValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  statDescription: {
    fontSize: 11,
    color: '#666',
    textAlign: 'center',
    marginTop: 4,
    lineHeight: 14,
  },
  historyButton: {
    backgroundColor: theme.colors.success, // modif Hamid: noir → vert
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  historyButtonText: {
    color: 'white',
    fontSize: 13,
    fontWeight: '600',
  },

  // Card Informations
  infoCard: {
    backgroundColor: 'white',
    marginHorizontal: 16,
    marginBottom: 12,
    borderRadius: 12,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  infoList: {
    gap: 12,
  },
  infoRow: {
    flexDirection: 'column',
  },
  infoKey: {
    fontSize: 13,
    fontWeight: '600',
    color: '#333',
    marginBottom: 2,
  },
  infoValue: {
    fontSize: 13,
    color: '#333',
  },
  techSection: {
    marginTop: 8,
  },
  techList: {
    marginTop: 8,
    gap: 8,
  },
  techPill: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 16,
    alignSelf: 'flex-start',
    gap: 6,
  },
  techEasy: {
    backgroundColor: '#4CAF50',
  },
  techMedium: {
    backgroundColor: '#FF9800',
  },
  techHard: {
    backgroundColor: '#F44336',
  },
  techName: {
    color: 'white',
    fontSize: 12,
    fontWeight: '600',
  },
  techLevel: {
    color: 'white',
    fontSize: 10,
  },
  bottomSpacer: {
    height: 20,
  },
});

export default ProfilScreen;