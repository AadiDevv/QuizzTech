import React from 'react';
import { View, Text, Image, StyleSheet, Button } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Ionicons } from '@expo/vector-icons';

const Tab = createBottomTabNavigator();

function AccueilScreen({ navigation }: any) {
  return (
    <View style={styles.container}>
      <Image 
        source={require('./assets/quiz.png')} 
        style={styles.image} 
      />
      <Text style={styles.title}>QuizzTech</Text>
      <Text style={styles.subtitle}>
        Testez vos connaissances !!!
      </Text>
      <View style={styles.button}>
        <Button 
          title="Commencer le Quiz" 
          onPress={() => navigation.navigate('Quizz')} 
          color="#4CAF50"
        />
      </View>
    </View>
  );
}

function ProfilScreen() {
  return (
    <View style={styles.center}>
      <Text>Page Profil</Text>
    </View>
  );
}

function QuizzScreen() {
  return (
    <View style={styles.center}>
      <Text>Page Quizz (à développer)</Text>
    </View>
  );
}

function StatsScreen() {
  return (
    <View style={styles.center}>
      <Text>Page Stats</Text>
    </View>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <Tab.Navigator
        screenOptions={({ route }) => ({
          tabBarIcon: ({ color, size }) => {
            let iconName;

            if (route.name === 'Accueil') {
              iconName = 'home';
            } else if (route.name === 'Profil') {
              iconName = 'person';
            } else if (route.name === 'Quizz') {
              iconName = 'school';
            } else if (route.name === 'Stats') {
              iconName = 'bar-chart';
            }

            return <Ionicons name={iconName as any} size={size} color={color} />;
          },
          tabBarActiveTintColor: '#4CAF50',
          tabBarInactiveTintColor: 'gray',
          headerShown: false,
        })}
      >
        <Tab.Screen name="Accueil" component={AccueilScreen} />
        <Tab.Screen name="Profil" component={ProfilScreen} />
        <Tab.Screen name="Quizz" component={QuizzScreen} />
        <Tab.Screen name="Stats" component={StatsScreen} />
      </Tab.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 20,
  },
  center: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  image: {
    width: 200,
    height: 200,
    marginBottom: 20,
    resizeMode: 'contain',
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
    color: '#666',
    marginBottom: 20,
  },
  button: {
    marginTop: 10,
    width: '60%',
  },
});
