import React, { useEffect, useState } from 'react';
import { View, Text, FlatList, ActivityIndicator, StyleSheet } from 'react-native';

function ClassementScreen() {
  const [stats, setStats] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://192.168.1.68:8000/stats')
      .then(response => response.json())
      .then(data => {
        setStats(data);
        setLoading(false);
      })
      .catch(error => {
        console.error('Erreur lors de la récupération des stats:', error);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
        <Text>Chargement du classement...</Text>
      </View>
    );
  }

  const renderItem = ({ item }) => (
    <View style={styles.card}>
      <Text style={styles.title}>👤 {item.username}</Text>
      <Text>📊 XP Total: {item.total_xp}</Text>
      <Text>📈 Niveau: {item.level_name}</Text>
      <Text>✅ Réussite: {(item.ratio_correct_answers * 100).toFixed(1)}%</Text>
      <Text>🧩 Catégorie: {item.category?.name || 'N/A'}</Text>
      <Text>🎯 Difficulté: {item.difficulty?.name || 'N/A'}</Text>
    </View>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={stats}
        keyExtractor={(item) => item.user_id.toString()}
        renderItem={renderItem}
      />
    </View>
  );
}

export default ClassementScreen;

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  card: {
    backgroundColor: '#f2f2f2',
    borderRadius: 10,
    padding: 16,
    marginBottom: 12,
  },
  title: {
    fontWeight: 'bold',
    fontSize: 16,
    marginBottom: 6,
  },
});
