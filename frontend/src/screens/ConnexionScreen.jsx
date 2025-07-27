import React, {useState, useContext} from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  Alert,
  ScrollView,
} from 'react-native';
import {authService} from '../services/authService';
import {AuthContext} from '../context/AuthContext';
import {styles} from '../styles/styles';

const ConnexionScreen = ({navigation}) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  
  const {login} = useContext(AuthContext);

  const handleConnexion = async () => {
    if (!email.trim() || !password.trim()) {
      Alert.alert('Erreur', 'Veuillez remplir tous les champs');
      return;
    }

    if (!email.includes('@')) {
      Alert.alert('Erreur', 'Veuillez entrer un email valide');
      return;
    }

    setLoading(true);

    try {
      const response = await authService.login(email.trim(), password);
      
      // 🔥 CORRECTION : utilise access_token au lieu de token
      await login(response.user, response.access_token);
      
      console.log('Connexion réussie:', response);
      // La navigation automatique se fait maintenant !
      
    } catch (error) {
      let errorMessage = 'Une erreur est survenue';
      
      if (error.statusCode === 401) {
        errorMessage = 'Email ou mot de passe incorrect';
      } else if (error.statusCode === 0) {
        errorMessage = 'Problème de connexion. Vérifiez votre réseau.';
      } else if (error.message) {
        errorMessage = error.message;
      }

      Alert.alert('Erreur de connexion', errorMessage);
      console.error('Erreur de connexion:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.scrollContainer}>
      <Text style={styles.titleAuth}>Connexion</Text>
      
      <TextInput
        style={styles.input}
        placeholder="Email"
        value={email}
        onChangeText={setEmail}
        keyboardType="email-address"
        autoCapitalize="none"
        autoCorrect={false}
        editable={!loading}
      />
      
      <TextInput
        style={styles.input}
        placeholder="Mot de passe"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
        autoCapitalize="none"
        editable={!loading}
      />
      
      <TouchableOpacity 
        style={[styles.buttonAuth, loading && styles.buttonDisabled]}
        onPress={handleConnexion}
        disabled={loading}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Connexion...' : 'Se connecter'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        style={styles.linkButton}
        onPress={() => navigation.navigate('Inscription')}
        disabled={loading}
      >
        <Text style={styles.linkText}>Pas de compte ? S'inscrire</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};

export default ConnexionScreen;
