import { api } from '../services/apiClient';
import { 
  showErrorToast, 
  showSuccessToast, 
  showInfoToast,
  handleError,
  parseApiError,
} from './ErrorUtils';
import { ErrorType } from '../types';

/**
 * 🧪 Utilitaires pour tester le système de gestion d'erreurs
 * À utiliser uniquement en développement
 */

/**
 * Interface pour simuler une erreur de validation FastAPI
 */
interface MockValidationError {
  response: {
    status: number;
    data: {
      detail: Array<{
        type: string;
        loc: string[];
        msg: string;
        ctx?: {
          reason?: string;
        };
      }>;
    };
  };
}

/**
 * Interface pour simuler une erreur métier
 */
interface MockBusinessError {
  response: {
    status: number;
    data: {
      detail: string;
    };
  };
}

/**
 * Interface pour simuler une erreur réseau
 */
interface MockNetworkError {
  message: string;
  code: string;
}

/**
 * 🎯 Teste tous les types de toasts
 */
export const testAllToasts = (): void => {
  if (!__DEV__) {
    console.warn('testAllToasts: Disponible uniquement en développement');
    return;
  }

  console.log('🧪 Test de tous les types de toasts...');

  // Toast de succès
  showSuccessToast('Ceci est un test de succès !', {
    title: '✅ Succès',
    duration: 3000
  });

  // Toast d'information après 1s
  setTimeout(() => {
    showInfoToast('Ceci est une information importante', {
      title: 'ℹ️ Information',
      duration: 3000
    });
  }, 1000);

  // Toast d'erreur de validation après 2s
  setTimeout(() => {
    showErrorToast({
      type: ErrorType.VALIDATION,
      message: 'Les données saisies ne sont pas valides'
    }, {
      title: '⚠️ Erreur de validation',
      duration: 4000
    });
  }, 2000);

  // Toast d'erreur réseau après 3s
  setTimeout(() => {
    showErrorToast({
      type: ErrorType.NETWORK,
      message: 'Impossible de contacter le serveur'
    }, {
      title: '🌐 Problème réseau',
      duration: 4000
    });
  }, 3000);

  // Toast d'erreur serveur après 4s
  setTimeout(() => {
    showErrorToast({
      type: ErrorType.SERVER,
      message: 'Le serveur a rencontré une erreur interne'
    }, {
      title: '🔥 Erreur serveur',
      duration: 4000
    });
  }, 4000);
};

/**
 * 🎭 Simule différents types d'erreurs API
 */
export const testApiErrors = (): void => {
  if (!__DEV__) {
    console.warn('testApiErrors: Disponible uniquement en développement');
    return;
  }

  console.log('🧪 Test des erreurs API...');

  // Simule une erreur 422 (validation)
  const mockValidationError: MockValidationError = {
    response: {
      status: 422,
      data: {
        detail: [
          {
            type: "value_error",
            loc: ["body", "email"],
            msg: "value is not a valid email address",
            ctx: {
              reason: "Il doit y avoir quelque chose après le symbole @"
            }
          }
        ]
      }
    }
  };

  // Simule une erreur 400 (métier)
  const mockBusinessError: MockBusinessError = {
    response: {
      status: 400,
      data: {
        detail: "Le nom d'utilisateur doit contenir au moins 3 caractères et être alphanumérique"
      }
    }
  };

  // Simule une erreur réseau
  const mockNetworkError: MockNetworkError = {
    message: "Network request failed",
    code: "NETWORK_ERROR"
  };

  // Test erreur de validation
  setTimeout(() => {
    const parsed = parseApiError(mockValidationError, 'Test Validation');
    showErrorToast(parsed, { title: '🧪 Test 422 - Validation' });
  }, 500);

  // Test erreur métier
  setTimeout(() => {
    const parsed = parseApiError(mockBusinessError, 'Test Business');
    showErrorToast(parsed, { title: '🧪 Test 400 - Métier' });
  }, 1500);

  // Test erreur réseau
  setTimeout(() => {
    const parsed = parseApiError(mockNetworkError, 'Test Network');
    showErrorToast(parsed, { title: '🧪 Test Réseau' });
  }, 2500);
};

/**
 * 🔧 Teste les méthodes API avec gestion d'erreurs
 * (requêtes vers des endpoints inexistants pour déclencher des erreurs)
 */
export const testApiClient = async (): Promise<void> => {
  if (!__DEV__) {
    console.warn('testApiClient: Disponible uniquement en développement');
    return;
  }

  console.log('🧪 Test du client API...');

  try {
    // Test GET vers endpoint inexistant
    await api.get('/test-nonexistent-endpoint');
  } catch (error) {
    console.log('✅ Erreur GET capturée:', (error as Error).message);
  }

  try {
    // Test POST avec données invalides
    await api.post('/users/login', { 
      email: 'invalid-email', 
      password: '123' 
    });
  } catch (error) {
    console.log('✅ Erreur POST capturée:', (error as Error).message);
  }

  try {
    // Test avec endpoint qui devrait retourner 422
    await api.post('/users/register', {
      username: 'ab', // Trop court
      email: 'invalid@', // Email invalide
      password: '123' // Trop court
    });
  } catch (error) {
    console.log('✅ Erreur validation capturée:', (error as Error).message);
  }
};

/**
 * 📊 Affiche les statistiques du client API
 */
export const showApiStats = (): void => {
  if (!__DEV__) return;

  const stats = api.getApiStats();
  console.log('📊 Statistiques API:', stats);
  
  showInfoToast(
    `Base URL: ${stats.baseURL}\nTimeout: ${stats.timeout}ms`, 
    { 
      title: '📊 Stats API',
      duration: 5000 
    }
  );
};

/**
 * 🎮 Menu de test complet (à utiliser dans un composant de dev)
 */
export const runAllTests = (): void => {
  if (!__DEV__) {
    console.warn('Tests disponibles uniquement en développement');
    return;
  }

  console.log('🎮 Démarrage de tous les tests...');
  
  showInfoToast('Démarrage des tests du système d\'erreurs', {
    title: '🎮 Tests en cours',
    duration: 2000
  });

  // Tests séquentiels avec délais
  setTimeout(() => testAllToasts(), 1000);
  setTimeout(() => testApiErrors(), 8000);
  setTimeout(() => showApiStats(), 15000);
  
  // Note: testApiClient() n'est pas inclus car il fait de vraies requêtes
  console.log('ℹ️ Pour tester le client API, appelez testApiClient() manuellement');
};

/**
 * 🧹 Nettoie tous les toasts (utile pendant les tests)
 */
export const clearAllToasts = (): void => {
  // react-native-toast-message n'a pas de méthode clear globale
  // mais on peut informer l'utilisateur
  showInfoToast('Aucun toast actif à nettoyer', {
    title: '🧹 Nettoyage',
    duration: 1000
  });
};

// Export par défaut pour faciliter les imports
const testErrorSystem = {
  testAllToasts,
  testApiErrors,
  testApiClient,
  showApiStats,
  runAllTests,
  clearAllToasts
};

export default testErrorSystem;
