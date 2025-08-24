// src/screens/ProfilScreen.tsx
import React, { useState, useContext, useEffect } from 'react'; // ✅ Ajout de useEffect
import { 
  View, 
  Text, 
  ScrollView, 
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  StatusBar,
  Platform,
  TextInput, // ✅ Ajout de TextInput
  Alert
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';
import StatisticsScreen from './StatisticsScreen';
import { AuthContext } from '../context/AuthContext'; // ✅ Ajout de l'import AuthContext
import AsyncStorage from '@react-native-async-storage/async-storage'; // ✅ Ajout AsyncStorage
import DateTimePicker from '@react-native-community/datetimepicker'; // ✅ Ajout DatePicker

function ProfilScreen() {
  const [showStats, setShowStats] = useState(false);
  // ✅ Récupération des données utilisateur depuis AuthContext
  const { user } = useContext(AuthContext);

  // ✅ État pour les champs éditables (sans photo)
  const [isEditing, setIsEditing] = useState(false);
  const [editableData, setEditableData] = useState({
    birthDate: '26/07/1998',
    job: 'Développeur Web'
  });
  
  // ✅ État pour le DatePicker
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [selectedDate, setSelectedDate] = useState(new Date(1998, 6, 26)); // 26/07/1998

  // ✅ Charger les données sauvegardées au démarrage
  useEffect(() => {
    loadUserProfile();
  }, []);

  const loadUserProfile = async () => {
    try {
      const saved = await AsyncStorage.getItem('userProfile');
      if (saved) {
        const data = JSON.parse(saved);
        // Ne pas charger profileImage depuis AsyncStorage, on le récupère du backend
        setEditableData({
          ...data,
          profileImage: null // Sera chargé séparément depuis le backend
        });
      }
    } catch (error) {
      console.log('Erreur lors du chargement du profil:', error);
    }
  };

  const saveUserProfile = async () => {
    try {
      // Sauvegarder seulement les données locales (pas l'image qui est sur le backend)
      const dataToSave = {
        birthDate: editableData.birthDate,
        job: editableData.job
        // profileImage exclu - géré par le backend
      };
      
      await AsyncStorage.setItem('userProfile', JSON.stringify(dataToSave));
      setIsEditing(false);
      Alert.alert('✅ Succès', 'Profil mis à jour avec succès !');
    } catch (error) {
      Alert.alert('❌ Erreur', 'Impossible de sauvegarder le profil');
    }
  };

  // ✅ Fonctions pour gérer la date
  const formatDate = (date) => {
    const day = date.getDate().toString().padStart(2, '0');
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const year = date.getFullYear();
    return `${day}/${month}/${year}`;
  };

  const onDateChange = (event, date) => {
    setShowDatePicker(false);
    if (date) {
      setSelectedDate(date);
      setEditableData({
        ...editableData,
        birthDate: formatDate(date)
      });
    }
  };

  const openDatePicker = () => {
    setShowDatePicker(true);
  };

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
              <Text style={styles.avatarLetter}>
                {user?.username?.charAt(0).toUpperCase() || 'U'}
              </Text>
            </View>
            <View style={styles.userInfo}>
              <Text style={styles.greeting}>Bonjour,</Text>
              <Text style={styles.userName}>
                {user?.username || 'Utilisateur'}
              </Text>
              <Text style={styles.userTitle}>Développeuse Full Stack</Text>
            </View>
          </View>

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

        {/* Card Informations */}
        <View style={styles.infoCard}>
          <View style={styles.infoCardHeader}>
            <Text style={styles.infoCardTitle}>Mes Informations</Text>
            <TouchableOpacity 
              style={styles.editButton}
              onPress={() => isEditing ? saveUserProfile() : setIsEditing(true)}
            >
              <Ionicons 
                name={isEditing ? "checkmark" : "create-outline"} 
                size={20} 
                color={isEditing ? theme.colors.success : "#666"} 
              />
              <Text style={[styles.editButtonText, isEditing && styles.saveButtonText]}>
                {isEditing ? 'SAUVER' : 'MODIFIER'}
              </Text>
            </TouchableOpacity>
          </View>
          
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
              {isEditing ? (
                Platform.OS === 'web' ? (
                  <TextInput
                    style={styles.editInput}
                    value={editableData.birthDate}
                    onChangeText={(text) => setEditableData({...editableData, birthDate: text})}
                    placeholder="DD/MM/YYYY"
                  />
                ) : (
                  <TouchableOpacity style={styles.dateButton} onPress={openDatePicker}>
                    <Text style={styles.dateButtonText}>{editableData.birthDate}</Text>
                    <Ionicons name="calendar-outline" size={16} color="#666" />
                  </TouchableOpacity>
                )
              ) : (
                <Text style={styles.infoValue}>{editableData.birthDate}</Text>
              )}
            </View>

            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Métier actuel ou métier visé: </Text>
              {isEditing ? (
                <TextInput
                  style={styles.editInput}
                  value={editableData.job}
                  onChangeText={(text) => setEditableData({...editableData, job: text})}
                  placeholder="Votre métier"
                />
              ) : (
                <Text style={styles.infoValue}>{editableData.job}</Text>
              )}
            </View>
          </View>
        </View>

        {/* DatePicker Modal */}
        {showDatePicker && Platform.OS !== 'web' && (
          <DateTimePicker
            value={selectedDate}
            mode="date"
            display={Platform.OS === 'ios' ? 'spinner' : 'default'}
            onChange={onDateChange}
            maximumDate={new Date()}
            minimumDate={new Date(1950, 0, 1)}
          />
        )}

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
  infoCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  infoCardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
  },
  editButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f0f0f0',
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 8,
  },
  editButtonText: {
    fontSize: 13,
    color: '#666',
    fontWeight: '600',
    marginLeft: 8,
  },
  saveButtonText: {
    color: theme.colors.success,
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
  editInput: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 10,
    fontSize: 13,
    color: '#333',
  },
  dateButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 10,
    fontSize: 13,
    color: '#333',
  },
  dateButtonText: {
    flex: 1,
    marginRight: 8,
  },
  bottomSpacer: {
    height: 20,
  },
});

export default ProfilScreen;