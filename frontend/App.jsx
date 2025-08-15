import React, { useContext } from 'react';
import { View, Text, ActivityIndicator, TouchableOpacity } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { Ionicons } from '@expo/vector-icons';
import { theme } from './src/styles/theme';

import HomeScreen from './src/screens/HomeScreen.tsx';
import MissionsScreen from './src/screens/MissionsScreen';
import ClassementScreen from './src/screens/ClassementScreen';
import ProfilScreen from './src/screens/ProfilScreen';

import InscriptionScreen from './src/screens/InscriptionScreen';
import ConnexionScreen from './src/screens/ConnexionScreen';
import QuizScreen from './src/screens/QuizScreen';

import { AuthProvider, AuthContext } from './src/context/AuthContext';

const Tab = createBottomTabNavigator();
const Stack = createNativeStackNavigator();

// Écran de chargement
function LoadingScreen() {
  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <ActivityIndicator size="large" color={theme.colors.success} />
      <Text style={{ marginTop: 10, fontSize: 16 }}>Chargement...</Text>
    </View>
  );
}

// Navigation pour les utilisateurs connectés (onglets)
function AuthenticatedTabs() {
  const { logout, user } = useContext(AuthContext);

  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ color, size }) => {
          let iconName = 'help';

          switch (route.name) {
            case 'Home':
              iconName = 'home';
              break;
            case 'Mes Missions':
              iconName = 'disc-outline';
              break;
            case 'Classement':
              iconName = 'podium-outline';
              break;
            case 'Profil':
              iconName = 'person';
              break;
          }

          return <Ionicons name={iconName} size={size} color={color} />;
        },
        tabBarActiveTintColor: theme.colors.success,
        tabBarInactiveTintColor: 'gray',
        headerTitle: `Bonjour ${user?.username || 'utilisateur'} !`,
        headerRight: () => (
          <TouchableOpacity 
            onPress={logout}
            style={{ marginRight: 15 }}
          >
            <Text style={{ fontSize: 24 }}>🔓</Text>
          </TouchableOpacity>
        ),
      })}
    >
      <Tab.Screen name="Home" component={HomeScreen} />
      <Tab.Screen name="Quiz" component={QuizScreen} />
      <Tab.Screen name="Mes Missions" component={MissionsScreen} />
      <Tab.Screen name="Classement" component={ClassementScreen} />
      <Tab.Screen name="Profil" component={ProfilScreen} />
    </Tab.Navigator>
  );
}

// Navigation pour les utilisateurs NON connectés (connexion/inscription)
function UnauthenticatedStack() {
  return (
    <Stack.Navigator
      screenOptions={{
        headerStyle: { backgroundColor: theme.colors.success },
        headerTintColor: '#fff',
        headerTitleStyle: { fontWeight: 'bold' },
      }}
    >
      <Stack.Screen
        name="Connexion"
        component={ConnexionScreen}
        options={({ navigation }) => ({
          title: '🔑 Connexion',
          headerRight: () => (
            <TouchableOpacity
              onPress={() => navigation.navigate('Inscription')}
              style={{ marginRight: 15 }}
            >
              <Text style={{ color: '#fff', fontSize: 16 }}>S'inscrire</Text>
            </TouchableOpacity>
          ),
        })}
      />
      <Stack.Screen
        name="Inscription"
        component={InscriptionScreen}
        options={{ title: '📝 Inscription' }}
      />
    </Stack.Navigator>
  );
}

// Composant qui décide quelle navigation afficher
function AppNavigator() {
  const { user, token } = useContext(AuthContext);
  
  // Si on a un utilisateur ET un token = connecté
  const isAuthenticated = user && token;

  // Affiche la navigation selon l'état de connexion
  return isAuthenticated ? <AuthenticatedTabs /> : <UnauthenticatedStack />;
}

export default function App() {
  return (
    <AuthProvider>
      <NavigationContainer>
        <AppNavigator />
      </NavigationContainer>
    </AuthProvider>
  );
}