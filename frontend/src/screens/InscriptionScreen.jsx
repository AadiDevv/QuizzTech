import React, {useState} from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ScrollView,
} from 'react-native';
import {newAuthService} from '../services/newAuthService';
import {showErrorToast} from '../utils/ErrorUtils';
import {styles} from '../styles/styles';

const InscriptionScreen = ({navigation}) => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [loading, setLoading] = useState(false);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  /**
   * ✅ Validation basique - juste la confirmation de mot de passe
   */
  const validateForm = () => {
    const {password, confirmPassword} = formData;
    
    if (password !== confirmPassword) {
      showErrorToast({ 
        type: 'VALIDATION', 
        message: 'Les mots de passe ne correspondent pas' 
      }, { title: 'Erreur de validation' });
      return false;
    }
    return true;
  };

  const handleInscription = async () => {
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    try {
      // Le newAuthService gère automatiquement les erreurs et affiche les toasts
      const response = await newAuthService.register(formData);
      
      // Redirection automatique vers la connexion après succès
      setTimeout(() => {
        navigation.navigate('Connexion');
      }, 2000); // Laisse le temps de voir le toast de succès
      
    } catch (error) {
      // L'erreur a déjà été affichée automatiquement via toast
      console.log('Inscription échouée:', error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={styles.scrollContainer}>
      <Text style={styles.titleAuth}>Inscription</Text>

      <TextInput
        style={styles.input}
        placeholder="Nom d'utilisateur"
        value={formData.username}
        onChangeText={(value) => handleInputChange('username', value)}
        autoCapitalize="none"
        editable={!loading}
      />

      <TextInput
        style={styles.input}
        placeholder="Email"
        value={formData.email}
        onChangeText={(value) => handleInputChange('email', value)}
        keyboardType="email-address"
        autoCapitalize="none"
        editable={!loading}
      />

      <TextInput
        style={styles.input}
        placeholder="Mot de passe"
        value={formData.password}
        onChangeText={(value) => handleInputChange('password', value)}
        secureTextEntry={true}
        editable={!loading}
      />

      <TextInput
        style={styles.input}
        placeholder="Confirmer le mot de passe"
        value={formData.confirmPassword}
        onChangeText={(value) => handleInputChange('confirmPassword', value)}
        secureTextEntry={true}
        editable={!loading}
      />

      <TouchableOpacity 
        style={[styles.buttonAuth, loading && styles.buttonDisabled]}
        onPress={handleInscription}
        disabled={loading}
      >
        <Text style={styles.buttonText}>
          {loading ? 'Inscription...' : 'S\'inscrire'}
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        style={styles.linkButton}
        onPress={() => navigation.navigate('Connexion')}
        disabled={loading}
      >
        <Text style={styles.linkText}>Déjà un compte ? Se connecter</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};

export default InscriptionScreen;
