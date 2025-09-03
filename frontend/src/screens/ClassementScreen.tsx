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
import AppHeader from '../components/AppHeader';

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
        <Text style={styles.points}>{Math.round(item.elo_rating)} pts</Text>
      </View>
    );
  };

 const renderGeneralRankingSection = () => {
  if (!user) return null;

  if (showFullGeneral) {
    // afficher tout le classement
    return (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Top général</Text>
        <View style={styles.cardContainer}>
          {generalRanking.map((item, index) => renderPlayerRow(item, index))}
          <TouchableOpacity
            style={styles.button}
            onPress={() => setShowFullGeneral(false)}
          >
            <Text style={styles.buttonText}>REPLIER</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  const userIndex = generalRanking.findIndex(
    (item) => item.username === user.username
  );

  if (userIndex === -1) {
    // utilisateur non trouvé, on affiche le top 5 classique
    return (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Top général</Text>
        <View style={styles.cardContainer}>
          {generalRanking.slice(0, 5).map((item, index) => renderPlayerRow(item, index))}
          <TouchableOpacity
            style={styles.button}
            onPress={() => setShowFullGeneral(true)}
          >
            <Text style={styles.buttonText}>AFFICHER TOUT LE CLASSEMENT</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  let displayedData = [];

  if (userIndex === 0) {
    displayedData = generalRanking.slice(0, 5);
  } else if (userIndex === 1) {
    displayedData = [
      generalRanking[0],
      generalRanking[1],
      ...generalRanking.slice(2, 5),
    ];
  } else if (userIndex === generalRanking.length - 1) {
    const len = generalRanking.length;
    displayedData = [
      generalRanking[0],
      generalRanking[1],
      generalRanking[len - 3],
      generalRanking[len - 2],
      generalRanking[len - 1],
    ];
  } else {
    displayedData = [
      generalRanking[0],
      generalRanking[1],
      generalRanking[userIndex - 1],
      generalRanking[userIndex],
      generalRanking[userIndex + 1],
    ];
  }

  // enlever doublons éventuels
  const uniqueDisplayed = Array.from(
    new Map(displayedData.map((item) => [item.user_id, item])).values()
  );

  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>Top général</Text>
      <View style={styles.cardContainer}>
        {uniqueDisplayed.map((item) =>
          renderPlayerRow(item, generalRanking.indexOf(item))
        )}
        <TouchableOpacity
          style={styles.button}
          onPress={() => setShowFullGeneral(true)}
        >
          <Text style={styles.buttonText}>AFFICHER TOUT LE CLASSEMENT</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};



  const renderWeeklyRankingSection = () => {
    return (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Top de la semaine</Text>
        <View style={styles.cardContainer}>
          {weeklyRanking.map((item, index) => renderPlayerRow(item, index))}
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
    <>
      <AppHeader title="Classement" icon="podium-outline" />
      <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
        {renderGeneralRankingSection()}
        {renderWeeklyRankingSection()}
      </ScrollView>
    </>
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
    backgroundColor: theme.colors.success, // modif Hamid: noir → vert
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
