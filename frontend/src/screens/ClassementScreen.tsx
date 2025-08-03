import React, { useEffect, useState, useContext } from 'react';
import {
  View,
  Text,
  ActivityIndicator,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Image,
} from 'react-native';
import { API_CONFIG } from '../config/api';
import { theme } from '../styles/theme';
import { AuthContext } from '../context/AuthContext';

const FAKE_AVATAR_URI =
  'https://media.istockphoto.com/id/1553217327/vector/user-profile-icon-avatar-person-sign-profile-picture-portrait-symbol-easily-editable-line.jpg?s=170667a&w=0&k=20&c=xUuHLFaa94WIFdV-XBgxX9SSsaJJgGQhE1Tmevqrytg=';

function ClassementScreen() {
  const { user } = useContext(AuthContext);
  const [generalRanking, setGeneralRanking] = useState([]);
  const [weeklyRanking, setWeeklyRanking] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showFullGeneral, setShowFullGeneral] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch(`${API_CONFIG.baseURL}/stats`);
        const data = await response.json();

        setGeneralRanking(data);
        setWeeklyRanking(data.slice(0, 5));
        setLoading(false);
      } catch (err) {
        console.error('Erreur lors de la récupération des stats:', err);
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const renderPlayerRow = (item, index) => {
    const isCurrentUser = user && item.username === user.username;

    return (
      <View
        key={item.user_id}
        style={[styles.playerCard, isCurrentUser && styles.highlightedCard]}
      >
        <Text style={styles.rankTextOutside}>{index + 1}</Text>

        <View style={styles.avatarCircle}>
          <Image
            source={{ uri: FAKE_AVATAR_URI }}
            style={styles.avatarImage}
            resizeMode="cover"
          />
        </View>

        <Text style={styles.username}>{item.username}</Text>
        <Text style={styles.points}>{Math.floor(item.total_xp)} points</Text>
      </View>
    );
  };

  const renderSection = (title, data, limit = null, toggle = false) => {
    const displayedData = limit && !toggle ? data.slice(0, limit) : data;

    return (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>{title}</Text>
        <View style={styles.cardContainer}>
          {displayedData.map((item, index) => renderPlayerRow(item, index))}

          {limit && (
            <TouchableOpacity
              style={styles.button}
              onPress={() => setShowFullGeneral(!showFullGeneral)}
            >
              <Text style={styles.buttonText}>
                {showFullGeneral ? 'REPLIER' : 'AFFICHER TOUT LE CLASSEMENT'}
              </Text>
            </TouchableOpacity>
          )}
        </View>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
        <Text style={styles.loadingText}>Chargement du classement...</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {renderSection('Top général', generalRanking, 6, showFullGeneral)}
      {renderSection('Top de la semaine', weeklyRanking)}
    </ScrollView>
  );
}

export default ClassementScreen;

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background,
    padding: theme.spacing.lg,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: theme.colors.background,
  },
  loadingText: {
    marginTop: theme.spacing.md,
    fontSize: 16,
    color: theme.colors.text,
  },
  section: {
    marginBottom: theme.spacing.xl,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: theme.spacing.md,
    color: theme.colors.text,
  },
  cardContainer: {
    backgroundColor: theme.colors.surface,
    borderRadius: theme.borderRadius.lg,
    padding: theme.spacing.md,
    ...theme.shadow.web,
  },
  playerCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#e0e0e0',
    paddingVertical: theme.spacing.sm, 
    paddingHorizontal: theme.spacing.sm,
    borderRadius: theme.borderRadius.md,
    marginBottom: theme.spacing.sm,
  },
  highlightedCard: {
    backgroundColor: '#fdf2d8',
    borderWidth: 1,
    borderColor: theme.colors.primary,
  },
  rankTextOutside: {
    fontWeight: 'bold',
    fontSize: 12,
    width: 20,
    textAlign: 'center',
    marginRight: theme.spacing.xxs,
    color: '#000',
  },
  avatarCircle: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#ccc',
    overflow: 'hidden',
    marginRight: theme.spacing.sm,
  },
  avatarImage: {
    width: '100%',
    height: '100%',
  },
  username: {
    flex: 1,
    fontSize: 14,
    fontWeight: '500',
    color: theme.colors.text,
    paddingRight: theme.spacing.sm,
  },
  points: {
    fontSize: 14,
    fontWeight: 'bold',
    color: theme.colors.text,
    paddingLeft: theme.spacing.sm,
  },
  button: {
    backgroundColor: '#222',
    paddingVertical: theme.spacing.md,
    borderRadius: theme.borderRadius.md,
    alignItems: 'center',
    marginTop: theme.spacing.md,
  },
  buttonText: {
    color: theme.colors.background,
    fontWeight: 'bold',
    fontSize: 14,
  },
});
