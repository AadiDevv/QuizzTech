/* ProfilScreen.tsx */

import React, { useState, useContext, useEffect } from 'react';
import { 
  View, 
  Text, 
  ScrollView, 
  TouchableOpacity,
  StyleSheet,
  SafeAreaView,
  StatusBar,
  Platform,
  TextInput,
  Alert
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { theme } from '../styles/theme';
import StatisticsScreen from './StatisticsScreen';
import { AuthContext } from '../context/AuthContext';
import { authService } from '../services/authService';
import AsyncStorage from "@react-native-async-storage/async-storage";
import AppHeader from '../components/AppHeader';

type Category = { id: number; name: string };
const PREFS_CATS_KEY = "prefs:quiz-categories";
const BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

function ProfilScreen() {
  const [showStats, setShowStats] = useState(false);
  const { user, updateUser, token } = useContext(AuthContext);

  // ✅ État pour l'édition du profil
  const [isEditing, setIsEditing] = useState(false);
  const [editingData, setEditingData] = useState({
    username: user?.username || '',
    email: user?.email || ''
  });
  const [loading, setLoading] = useState(false);

  // Catégories API + sélection fine (doit être DANS le composant)
const [allCategories, setAllCategories] = useState<Category[]>([]);
const [selectedCategories, setSelectedCategories] = useState<string[]>([]);

// Charger catégories API + préférences fines au mount
useEffect(() => {
  (async () => {
    // ⛔️ Tant qu'on n'a pas le token, on attend (évite un premier call 401)
    if (!token) return;

    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      headers.Authorization = `Bearer ${token}`;
      const res = await fetch(`${BASE_URL}/types/categories`, { headers });

      if (!res.ok) {
        console.debug("[Profil] categories fetch failed:", res.status);
        setAllCategories([]); // évite de rester en état indéfini
      } else {
        const cats = (await res.json()) as Category[];
        setAllCategories(cats);
      }
    } catch (e) {
      console.debug("[Profil] categories fetch error:", e);
      setAllCategories([]);
    }

    // Charger la sélection fine (peut être faite sans token)
    try {
      const raw = await AsyncStorage.getItem(PREFS_CATS_KEY);
      if (raw) setSelectedCategories(JSON.parse(raw));
    } catch (e) {
      console.debug("[Profil] prefs load error:", e);
    }
  })();
}, [token]); // ✅ écouter le token


function toggleCategory(name: string) {
  setSelectedCategories((prev) => {
    const has = prev.includes(name);
    const next = has ? prev.filter((n) => n !== name) : [...prev, name];
    AsyncStorage.setItem(PREFS_CATS_KEY, JSON.stringify(next)).catch(() => {});
    return next;
  });
}


  // ✅ Fonction pour sauvegarder les modifications
  const saveProfile = async () => {
    try {
      setLoading(true);
      
      // Préparer les données à envoyer (seulement les champs modifiés)
      const updateData: { username?: string; email?: string } = {};
      if (editingData.username !== user?.username) {
        updateData.username = editingData.username;
      }
      if (editingData.email !== user?.email) {
        updateData.email = editingData.email;
      }

      // Si aucun changement, ne pas appeler l'API
      if (Object.keys(updateData).length === 0) {
        setIsEditing(false);
        return;
      }

      // Appeler l'API
      const updatedUser = await authService.updateProfile(updateData);
      
      // Mettre à jour le contexte avec les nouvelles données
      await updateUser(updatedUser);
      
      setIsEditing(false);
      Alert.alert('✅ Succès', 'Profil mis à jour avec succès !');
    } catch (error) {
      Alert.alert('❌ Erreur', error instanceof Error ? error.message : 'Impossible de sauvegarder le profil');
    } finally {
      setLoading(false);
    }
  };

  // ✅ Fonction pour annuler l'édition
  const cancelEdit = () => {
    setEditingData({
      username: user?.username || '',
      email: user?.email || ''
    });
    setIsEditing(false);
  };

  if (showStats) {
    return <StatisticsScreen onBack={() => setShowStats(false)} />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar backgroundColor={theme.colors.background} barStyle="dark-content" />
      
      {/* Header Mobile */}
 <AppHeader
   title="Profil"
   icon="person"
   rightAction={
     <TouchableOpacity>
       <Ionicons name="notifications-outline" size={22} color={theme.colors.text} />
     </TouchableOpacity>
   }
 />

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
              {/* ✅ Suppression de userTitle avec le métier */}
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
            {/* ✅ Bouton d'édition */}
            {!isEditing ? (
              <TouchableOpacity 
                style={styles.editButton}
                onPress={() => setIsEditing(true)}
              >
                <Ionicons name="create-outline" size={20} color="#666" />
                <Text style={styles.editButtonText}>MODIFIER</Text>
              </TouchableOpacity>
            ) : (
              <View style={styles.editActions}>
                <TouchableOpacity 
                  style={[styles.editButton, styles.cancelButton]}
                  onPress={cancelEdit}
                  disabled={loading}
                >
                  <Ionicons name="close" size={20} color="#666" />
                  <Text style={styles.editButtonText}>ANNULER</Text>
                </TouchableOpacity>
                <TouchableOpacity 
                  style={[styles.editButton, styles.saveButton]}
                  onPress={saveProfile}
                  disabled={loading}
                >
                  <Ionicons name="checkmark" size={20} color={theme.colors.success} />
                  <Text style={[styles.editButtonText, styles.saveButtonText]}>
                    {loading ? 'SAUVEGARDE...' : 'SAUVER'}
                  </Text>
                </TouchableOpacity>
              </View>
            )}
          </View>
          
          <View style={styles.infoList}>
            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Pseudo: </Text>
              {isEditing ? (
                <TextInput
                  style={styles.editInput}
                  value={editingData.username}
                  onChangeText={(text) => setEditingData({...editingData, username: text})}
                  placeholder="Votre pseudo"
                  autoCapitalize="none"
                />
              ) : (
                <Text style={styles.infoValue}>
                  {user?.username || 'Non défini'}
                </Text>
              )}
            </View>

            <View style={styles.infoRow}>
              <Text style={styles.infoKey}>Adresse mail: </Text>
              {isEditing ? (
                <TextInput
                  style={styles.editInput}
                  value={editingData.email}
                  onChangeText={(text) => setEditingData({...editingData, email: text})}
                  placeholder="Votre email"
                  keyboardType="email-address"
                  autoCapitalize="none"
                />
              ) : (
                <Text style={styles.infoValue}>
                  {user?.email || 'Non défini'}
                </Text>
              )}
            </View>




          </View>
        </View>

                  {/* + ADD: Langages/Technos favorites */}
<View style={[styles.infoCard, { marginTop: 12 }]}>
  <View style={styles.infoCardHeader}>
    <Text style={styles.infoCardTitle}>Langages / technos à pratiquer</Text>
  </View>

  <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
    {allCategories.map((c) => {
      const active = selectedCategories.includes(c.name);
      return (
        <TouchableOpacity
          key={c.id ?? c.name}
          onPress={() => toggleCategory(c.name)}
          style={[
            styles.prefChip,
            active && styles.prefChipActive,
          ]}
          activeOpacity={0.7}
        >
          <Text style={[styles.prefChipText, active && styles.prefChipTextActive]}>
            {c.name}
          </Text>
        </TouchableOpacity>
      );
    })}
  </View>
  {allCategories.length === 0 && (
   <Text style={{ marginTop: 8, color: theme.colors.textSecondary }}>
     Aucune catégorie à afficher. Vérifie ta connexion ou ta session.
   </Text>
 )}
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
    backgroundColor: theme.colors.background ,
  },
mobileHeader: {
  backgroundColor: theme.colors.background,
  borderBottomColor: theme.colors.border,
  paddingHorizontal: theme.spacing.lg,
  paddingVertical: theme.spacing.md,
},
headerTitle: { color: theme.colors.text },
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
    backgroundColor: theme.colors.success,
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
  editActions: {
    flexDirection: 'row',
    gap: 8,
  },
  cancelButton: {
    backgroundColor: '#f0f0f0',
  },
  saveButton: {
    backgroundColor: '#e8f5e8',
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
    backgroundColor: '#f9f9f9',
  },
  bottomSpacer: {
    height: 20,
  },prefChip: {
  borderWidth: 1,
  borderColor: theme.colors.border,
  borderRadius: 999,
  paddingVertical: 6,
  paddingHorizontal: 12,
  backgroundColor: theme.colors.background,
},
prefChipText: {
  color: theme.colors.text,
  fontSize: 12,
},
prefChipActive: {
  backgroundColor: theme.colors.success,
  borderColor: theme.colors.success,
},
prefChipTextActive: {
  color: theme.colors.background,
  fontWeight: "700",
}

});

export default ProfilScreen;