// App.tsx
import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { Ionicons } from '@expo/vector-icons';
import { theme } from './src/styles/theme';

// import des vrais écrans
import QuizScreen from './src/screens/QuizScreen';
import MissionsScreen from './src/screens/MissionsScreen';
import ClassementScreen from './src/screens/ClassementScreen';
import ProfilScreen from './src/screens/ProfilScreen';

const Tab = createBottomTabNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Tab.Navigator
        screenOptions={({ route }) => ({
          tabBarIcon: ({ color, size }) => {
            let iconName = 'help';

            switch (route.name) {
              case 'Mes Quiz':
                iconName = 'clipboard-outline';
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

            return <Ionicons name={iconName as any} size={size} color={color} />;
          },
          tabBarActiveTintColor: theme.colors.success,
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
