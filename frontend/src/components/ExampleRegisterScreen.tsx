import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
// Utilisation du type any pour la navigation (compatible avec votre setup)
type NavigationProp = any;
import { api } from '../services/apiClient';
import { showErrorToast, showSuccessToast } from '../utils/ErrorUtils';
import { RegisterRequest } from '../types';

/**
 * Props pour l'écran d'inscription
 */
interface ExampleRegisterScreenProps {
  navigation: NavigationProp;
}

/**
 * Interface pour les données du formulaire
 */
interface FormData extends RegisterRequest {
  confirmPassword: string;
}

/**
 * Interface pour les erreurs de validation
 */
interface FormErrors {
  username?: string;
  email?: string;
  password?: string;
  confirmPassword?: string;
}

/**
 * 📝 Exemple d'écran d'inscription modernisé
 * Utilise le système complet de gestion d'erreurs avec toasts
 */
const ExampleRegisterScreen: React.FC<ExampleRegisterScreenProps> = ({ navigation }) => {
  const [formData, setFormData] = useState<FormData>({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [loading, setLoading] = useState<boolean>(false);
  const [errors, setErrors] = useState<FormErrors>({});

  /**
   * 📝 Gestion des changements de champs
   */
  const handleInputChange = (field: keyof FormData, value: string): void => {
    setFormData(prev => ({
      ...prev,
      [field]: value,
    }));
    
    // Efface l'erreur du champ quand l'utilisateur tape
    if (errors[field]) {
      setErrors(prev => ({
        ...prev,
        [field]: undefined,
      }));
    }
  };

  /**
   * ✅ Validation côté client avec feedback visuel
   */
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};
    const { username, email, password, confirmPassword } = formData;

    // Validation nom d'utilisateur
    if (!username.trim()) {
      newErrors.username = 'Le nom d\'utilisateur est requis';
    } else if (username.length < 3) {
      newErrors.username = 'Le nom d\'utilisateur doit contenir au moins 3 caractères';
    }

    // Validation email basique
    if (!email.trim()) {
      newErrors.email = 'L\'email est requis';
    } else if (!email.includes('@')) {
      newErrors.email = 'Format d\'email invalide';
    }

    // Validation mot de passe
    if (!password) {
      newErrors.password = 'Le mot de passe est requis';
    } else if (password.length < 6) {
      newErrors.password = 'Le mot de passe doit contenir au moins 6 caractères';
    }

    // Validation confirmation
    if (password !== confirmPassword) {
      newErrors.confirmPassword = 'Les mots de passe ne correspondent pas';
    }

    setErrors(newErrors);

    // Affiche le premier toast d'erreur s'il y en a
    const firstError = Object.values(newErrors)[0];
    if (firstError) {
      showErrorToast({
        type: 'VALIDATION' as any,
        message: firstError
      }, { title: '⚠️ Validation échouée' });
      return false;
    }

    return true;
  };

  /**
   * 🚀 Gestion de l'inscription avec le nouveau système
   */
  const handleRegister = async (): Promise<void> => {
    if (!validateForm()) {
      return;
    }

    setLoading(true);

    try {
      // Utilisation directe du client API avec gestion automatique des erreurs
      const { confirmPassword, ...registerData } = formData;
      const response = await api.register(registerData);

      // Le toast de succès est déjà affiché par le client API
      // Redirection après un délai
      setTimeout(() => {
        navigation.navigate('Connexion');
      }, 2500);

    } catch (error) {
      // L'erreur a déjà été traitée automatiquement
      console.log('Inscription échouée:', (error as Error).message);
      
      // On pourrait ajouter une logique spécifique selon le type d'erreur
      if ('response' in (error as any) && (error as any).response?.status === 422) {
        // Par exemple, focus sur le premier champ en erreur
        console.log('Erreurs de validation détectées');
      }
    } finally {
      setLoading(false);
    }
  };

  /**
   * 🎨 Exemple d'utilisation manuelle des toasts (sans API)
   */
  const handleTestToasts = (): void => {
    // Toast d'information
    showSuccessToast('Ceci est un test de notification de succès !', {
      title: '✅ Test réussi',
      duration: 3000
    });

    // Toast d'erreur après délai
    setTimeout(() => {
      showErrorToast({
        type: 'VALIDATION' as any,
        message: 'Ceci est un exemple d\'erreur de validation'
      }, { 
        title: '⚠️ Test d\'erreur',
        duration: 4000
      });
    }, 1000);
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView contentContainerStyle={styles.scrollContainer}>
        <Text style={styles.title}>📝 Inscription</Text>
        <Text style={styles.subtitle}>Créez votre compte QuizzTech</Text>

        {/* Nom d'utilisateur */}
        <View style={styles.inputContainer}>
          <Text style={styles.label}>Nom d'utilisateur</Text>
          <TextInput
            style={[styles.input, errors.username && styles.inputError]}
            placeholder="Votre nom d'utilisateur"
            value={formData.username}
            onChangeText={(value) => handleInputChange('username', value)}
            autoCapitalize="none"
            editable={!loading}
          />
          {errors.username && (
            <Text style={styles.errorText}>{errors.username}</Text>
          )}
        </View>

        {/* Email */}
        <View style={styles.inputContainer}>
          <Text style={styles.label}>Email</Text>
          <TextInput
            style={[styles.input, errors.email && styles.inputError]}
            placeholder="votre@email.com"
            value={formData.email}
            onChangeText={(value) => handleInputChange('email', value)}
            keyboardType="email-address"
            autoCapitalize="none"
            editable={!loading}
          />
          {errors.email && (
            <Text style={styles.errorText}>{errors.email}</Text>
          )}
        </View>

        {/* Mot de passe */}
        <View style={styles.inputContainer}>
          <Text style={styles.label}>Mot de passe</Text>
          <TextInput
            style={[styles.input, errors.password && styles.inputError]}
            placeholder="Votre mot de passe"
            value={formData.password}
            onChangeText={(value) => handleInputChange('password', value)}
            secureTextEntry
            editable={!loading}
          />
          {errors.password && (
            <Text style={styles.errorText}>{errors.password}</Text>
          )}
        </View>

        {/* Confirmation mot de passe */}
        <View style={styles.inputContainer}>
          <Text style={styles.label}>Confirmer le mot de passe</Text>
          <TextInput
            style={[styles.input, errors.confirmPassword && styles.inputError]}
            placeholder="Confirmez votre mot de passe"
            value={formData.confirmPassword}
            onChangeText={(value) => handleInputChange('confirmPassword', value)}
            secureTextEntry
            editable={!loading}
          />
          {errors.confirmPassword && (
            <Text style={styles.errorText}>{errors.confirmPassword}</Text>
          )}
        </View>

        {/* Bouton d'inscription */}
        <TouchableOpacity
          style={[styles.button, loading && styles.buttonDisabled]}
          onPress={handleRegister}
          disabled={loading}
        >
          <Text style={styles.buttonText}>
            {loading ? '⏳ Inscription...' : '🚀 S\'inscrire'}
          </Text>
        </TouchableOpacity>

        {/* Bouton de test des toasts (développement) */}
        {__DEV__ && (
          <TouchableOpacity
            style={[styles.button, styles.buttonSecondary]}
            onPress={handleTestToasts}
          >
            <Text style={styles.buttonTextSecondary}>
              🧪 Tester les notifications
            </Text>
          </TouchableOpacity>
        )}

        {/* Lien vers connexion */}
        <TouchableOpacity
          style={styles.linkButton}
          onPress={() => navigation.navigate('Connexion')}
          disabled={loading}
        >
          <Text style={styles.linkText}>
            Déjà un compte ? Se connecter
          </Text>
        </TouchableOpacity>
      </ScrollView>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  scrollContainer: {
    flexGrow: 1,
    justifyContent: 'center',
    padding: 20,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
    color: '#2c3e50',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 30,
    color: '#7f8c8d',
  },
  inputContainer: {
    marginBottom: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 8,
    color: '#2c3e50',
  },
  input: {
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 15,
    fontSize: 16,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 1,
    },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  inputError: {
    borderColor: '#e74c3c',
    borderWidth: 2,
  },
  errorText: {
    color: '#e74c3c',
    fontSize: 14,
    marginTop: 5,
    fontWeight: '500',
  },
  button: {
    backgroundColor: '#27ae60',
    borderRadius: 8,
    padding: 15,
    alignItems: 'center',
    marginTop: 10,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.2,
    shadowRadius: 4,
    elevation: 3,
  },
  buttonDisabled: {
    backgroundColor: '#95a5a6',
    shadowOpacity: 0,
    elevation: 0,
  },
  buttonSecondary: {
    backgroundColor: '#3498db',
    marginTop: 10,
  },
  buttonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
  buttonTextSecondary: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  linkButton: {
    marginTop: 20,
    alignItems: 'center',
  },
  linkText: {
    color: '#3498db',
    fontSize: 16,
    fontWeight: '500',
  },
});

export default ExampleRegisterScreen;
