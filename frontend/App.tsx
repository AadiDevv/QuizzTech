import React from 'react';
import { View, Text, Image, StyleSheet, Button } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Ionicons } from '@expo/vector-icons/';

const Tab = createBottomTabNavigator();

function QuizScreen({ navigation }: any) {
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

function MissionsScreen() {
  return (
    <View style={styles.center}>
      <Text>Mes Missions</Text>
    </View>
  );
}

function ClassementScreen() {
  return (
    <View style={styles.center}>
      <Text>Classement (à développer)</Text>
    </View>
  );
}

function ProfilScreen() {
  return (
    <View style={styles.center}>
      <Text>Profil</Text>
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

            if (route.name === 'Mes Quiz') {
              iconName = 'clipboard-outline';
            } else if (route.name === 'Mes Missions') {
              iconName = 'disc-outline';
            } else if (route.name === 'Classement') {
              iconName = 'podium-outline';
            } else if (route.name === 'Profil') {
              iconName = 'person';
            }

            return <Ionicons name={iconName as any} size={size} color={color} />;
          },
          tabBarActiveTintColor: '#4CAF50',
          tabBarInactiveTintColor: 'gray',
          headerShown: false,
        })}
      >
        <Tab.Screen name="Mes Quiz" component={QuizScreen} />
        <Tab.Screen name="Mes Missions" component={MissionsScreen} />
        <Tab.Screen name="Classement" component={ClassementScreen} />
        <Tab.Screen name="Profil" component={ProfilScreen} />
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
