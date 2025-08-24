import React from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  ViewStyle,
  TextStyle,
} from 'react-native';
import errorTestSystem from '../utils/testErrorSystem';

/**
 * 🧪 Panneau de test pour le système de gestion d'erreurs
 * À utiliser uniquement en développement
 * 
 * Usage:
 * import ErrorTestPanel from '../components/ErrorTestPanel';
 * 
 * // Dans votre écran de développement:
 * {__DEV__ && <ErrorTestPanel />}
 */
const ErrorTestPanel: React.FC = () => {
  if (!__DEV__) {
    return null; // Ne s'affiche pas en production
  }

  return (
    <ScrollView style={styles.container}>
      <Text style={styles.title}>🧪 Tests du Système d'Erreurs</Text>
      <Text style={styles.subtitle}>
        Panneau de développement pour tester les notifications toast
      </Text>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🍞 Tests des Toasts</Text>
        
        <TouchableOpacity
          style={[styles.button, styles.primaryButton]}
          onPress={errorTestSystem.testAllToasts}
        >
          <Text style={styles.buttonText}>Tester tous les types de toasts</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.button, styles.secondaryButton]}
          onPress={errorTestSystem.testApiErrors}
        >
          <Text style={styles.buttonTextSecondary}>Simuler erreurs API</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🔧 Tests du Client API</Text>
        
        <TouchableOpacity
          style={[styles.button, styles.warningButton]}
          onPress={errorTestSystem.testApiClient}
        >
          <Text style={styles.buttonText}>Tester vraies requêtes API</Text>
        </TouchableOpacity>
        
        <Text style={styles.warning}>
          ⚠️ Ce test fait de vraies requêtes vers le backend
        </Text>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>📊 Informations</Text>
        
        <TouchableOpacity
          style={[styles.button, styles.infoButton]}
          onPress={errorTestSystem.showApiStats}
        >
          <Text style={styles.buttonText}>Voir stats API</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.button, styles.successButton]}
          onPress={errorTestSystem.runAllTests}
        >
          <Text style={styles.buttonText}>🎮 TOUS LES TESTS</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.footer}>
        <Text style={styles.footerText}>
          💡 Ce panneau n'apparaît qu'en mode développement
        </Text>
      </View>
    </ScrollView>
  );
};

interface Styles {
  container: ViewStyle;
  title: TextStyle;
  subtitle: TextStyle;
  section: ViewStyle;
  sectionTitle: TextStyle;
  button: ViewStyle;
  primaryButton: ViewStyle;
  secondaryButton: ViewStyle;
  successButton: ViewStyle;
  warningButton: ViewStyle;
  infoButton: ViewStyle;
  buttonText: TextStyle;
  buttonTextSecondary: TextStyle;
  warning: TextStyle;
  footer: ViewStyle;
  footerText: TextStyle;
}

const styles = StyleSheet.create<Styles>({
  container: {
    backgroundColor: '#f8f9fa',
    padding: 20,
    borderRadius: 12,
    margin: 10,
    borderWidth: 2,
    borderColor: '#e9ecef',
    borderStyle: 'dashed',
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 8,
    color: '#2c3e50',
  },
  subtitle: {
    fontSize: 14,
    textAlign: 'center',
    marginBottom: 20,
    color: '#6c757d',
    fontStyle: 'italic',
  },
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 12,
    color: '#495057',
  },
  button: {
    borderRadius: 8,
    padding: 12,
    alignItems: 'center',
    marginBottom: 8,
  },
  primaryButton: {
    backgroundColor: '#007bff',
  },
  secondaryButton: {
    backgroundColor: '#6c757d',
  },
  successButton: {
    backgroundColor: '#28a745',
  },
  warningButton: {
    backgroundColor: '#ffc107',
  },
  infoButton: {
    backgroundColor: '#17a2b8',
  },
  buttonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  buttonTextSecondary: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  warning: {
    fontSize: 12,
    color: '#dc3545',
    fontStyle: 'italic',
    textAlign: 'center',
    marginTop: 4,
  },
  footer: {
    marginTop: 20,
    padding: 12,
    backgroundColor: '#e9ecef',
    borderRadius: 8,
  },
  footerText: {
    fontSize: 12,
    textAlign: 'center',
    color: '#6c757d',
  },
});

export default ErrorTestPanel;
