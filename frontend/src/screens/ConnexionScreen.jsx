import React, {useState, useContext} from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  Alert,
  ScrollView,
  Image,
} from 'react-native';
import Logo from "../assets/logo.png";
import {newAuthService} from '../services/newAuthService';
import {AuthContext} from '../context/AuthContext';
import {styles} from '../styles/styles';

const ConnexionScreen = ({navigation}) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  
  const {login} = useContext(AuthContext);

  /**
   * 🔐 Connexion - utilise le nouveau système de gestion d'erreurs automatique
   */
  const handleConnexion = async () => {
    setLoading(true);

    try {
      // Le newAuthService gère automatiquement les erreurs et affiche les toasts
      const response = await newAuthService.login(email, password);
      await login(response.user, response.access_token);
      
    } catch (error) {
      // L'erreur a déjà été affichée automatiquement via toast
      // Pas besoin de gestion manuelle ici
      console.log('Connexion échouée:', error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.scrollContainer}>
      <View style={{flexDirection: 'row', justifyContent: 'space-between'}}>
        <Image
        source={Logo}
        style={{ width: 64, height: 64, marginBottom: 8 ,}}
        resizeMode="contain"
        accessibilityLabel="Logo QuizTech"
      />
      </View>
      <Text style={styles.titleAuth}>Bienvenue sur QuizTech</Text>
      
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
