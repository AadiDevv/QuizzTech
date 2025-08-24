import Toast from 'react-native-toast-message';

/**
 * 🎯 Utilitaires pour la gestion centralisée des erreurs
 * Supporte les formats d'erreurs complexes du backend
 */

/**
 * Types d'erreurs supportés
 */
export const ERROR_TYPES = {
  NETWORK: 'NETWORK',
  VALIDATION: 'VALIDATION',
  SERVER: 'SERVER',
  AUTHENTICATION: 'AUTHENTICATION',
  UNKNOWN: 'UNKNOWN'
};

/**
 * 🔍 Parse une erreur backend selon les différents formats possibles
 * @param {Error|Object} error - L'erreur à parser
 * @param {string} context - Le contexte où l'erreur s'est produite (pour les logs)
 * @returns {Object} - Erreur normalisée
 */
export const parseApiError = (error, context = 'API') => {
  console.log(`🔍 [${context}] Parsing error:`, error);

  // Structure de base de l'erreur normalisée
  const parsedError = {
    type: ERROR_TYPES.UNKNOWN,
    message: 'Une erreur inattendue s\'est produite',
    details: null,
    statusCode: null,
    originalError: error
  };

  try {
    // 🌐 Erreur réseau (pas de réponse serveur)
    if (error.message && (
      error.message.includes('Network request failed') ||
      error.message.includes('fetch') ||
      error.code === 'NETWORK_ERROR' ||
      !error.response
    )) {
      parsedError.type = ERROR_TYPES.NETWORK;
      parsedError.message = 'Problème de connexion réseau. Vérifiez votre connexion internet.';
      return parsedError;
    }

    // 📡 Erreur avec réponse du serveur
    const response = error.response;
    const data = response?.data || error.details || error;
    
    if (response) {
      parsedError.statusCode = response.status;
    }

    // 🎯 Parse selon le format de l'erreur backend
    if (data && data.detail) {
      
      // Format 422 - Erreurs de validation (tableau d'objets)
      if (Array.isArray(data.detail)) {
        parsedError.type = ERROR_TYPES.VALIDATION;
        
        // Extrait le premier message d'erreur ou combine plusieurs
        if (data.detail.length > 0) {
          const firstError = data.detail[0];
          
          // Utilise ctx.reason si disponible, sinon msg
          let message = firstError.ctx?.reason || firstError.msg || 'Erreur de validation';
          
          // Si plusieurs erreurs, on peut les combiner
          if (data.detail.length > 1) {
            const messages = data.detail
              .map(err => err.ctx?.reason || err.msg)
              .filter(Boolean)
              .slice(0, 3); // Maximum 3 messages
            
            message = messages.join(', ');
          }
          
          parsedError.message = message;
          parsedError.details = {
            validationErrors: data.detail,
            fields: data.detail.map(err => err.loc?.[err.loc.length - 1]).filter(Boolean)
          };
        }
      } 
      // Format 400 - Erreurs métier (string)
      else if (typeof data.detail === 'string') {
        parsedError.type = ERROR_TYPES.SERVER;
        parsedError.message = data.detail;
      }
    } 
    // Format alternatif avec 'message'
    else if (data && data.message) {
      parsedError.type = ERROR_TYPES.SERVER;
      parsedError.message = data.message;
    }
    // Erreur avec status code mais sans format standard
    else if (response?.status) {
      switch (response.status) {
        case 401:
          parsedError.type = ERROR_TYPES.AUTHENTICATION;
          parsedError.message = 'Identifiants incorrects ou session expirée';
          break;
        case 403:
          parsedError.type = ERROR_TYPES.AUTHENTICATION;
          parsedError.message = 'Accès non autorisé';
          break;
        case 404:
          parsedError.type = ERROR_TYPES.SERVER;
          parsedError.message = 'Ressource non trouvée';
          break;
        case 500:
          parsedError.type = ERROR_TYPES.SERVER;
          parsedError.message = 'Erreur interne du serveur';
          break;
        default:
          parsedError.type = ERROR_TYPES.SERVER;
          parsedError.message = `Erreur HTTP ${response.status}`;
      }
    }

  } catch (parseError) {
    console.error(`❌ [${context}] Erreur lors du parsing:`, parseError);
    parsedError.message = 'Erreur lors du traitement de la réponse serveur';
  }

  return parsedError;
};

/**
 * 📱 Affiche une notification toast selon le type d'erreur
 * @param {Object} parsedError - Erreur parsée
 * @param {Object} options - Options d'affichage
 */
export const showErrorToast = (parsedError, options = {}) => {
  const {
    title = 'Erreur',
    duration = 4000,
    position = 'top'
  } = options;

  // Couleurs selon le type d'erreur
  const toastConfig = {
    [ERROR_TYPES.NETWORK]: {
      type: 'error',
      text1: '🌐 Problème de connexion',
      backgroundColor: '#FF6B6B',
    },
    [ERROR_TYPES.VALIDATION]: {
      type: 'error',
      text1: '⚠️ Données invalides',
      backgroundColor: '#FF8E53',
    },
    [ERROR_TYPES.AUTHENTICATION]: {
      type: 'error',
      text1: '🔐 Authentification',
      backgroundColor: '#FF6B6B',
    },
    [ERROR_TYPES.SERVER]: {
      type: 'error',
      text1: title,
      backgroundColor: '#FF6B6B',
    },
    [ERROR_TYPES.UNKNOWN]: {
      type: 'error',
      text1: '❌ Erreur inconnue',
      backgroundColor: '#FF6B6B',
    }
  };

  const config = toastConfig[parsedError.type] || toastConfig[ERROR_TYPES.UNKNOWN];

  Toast.show({
    type: config.type,
    text1: config.text1,
    text2: parsedError.message,
    visibilityTime: duration,
    position: position,
    topOffset: 60,
    bottomOffset: 40,
  });
};

/**
 * 📝 Log l'erreur pour le développement
 * @param {Object} parsedError - Erreur parsée
 * @param {string} context - Contexte de l'erreur
 */
export const logError = (parsedError, context = 'APP') => {
  const logLevel = __DEV__ ? 'error' : 'warn';
  
  console[logLevel](`🔥 [${context}] Erreur capturée:`, {
    type: parsedError.type,
    message: parsedError.message,
    statusCode: parsedError.statusCode,
    details: parsedError.details,
    timestamp: new Date().toISOString(),
    context
  });

  // En production, on pourrait envoyer à un service de monitoring
  if (!__DEV__) {
    // Exemple: Sentry.captureException(parsedError.originalError);
  }
};

/**
 * 🎯 Fonction principale pour gérer une erreur complètement
 * Parse, logue et affiche l'erreur
 * @param {Error|Object} error - L'erreur originale
 * @param {string} context - Le contexte
 * @param {Object} toastOptions - Options pour le toast
 */
export const handleError = (error, context = 'APP', toastOptions = {}) => {
  const parsedError = parseApiError(error, context);
  logError(parsedError, context);
  showErrorToast(parsedError, toastOptions);
  return parsedError;
};

/**
 * 🎉 Affiche une notification de succès
 * @param {string} message - Message de succès
 * @param {Object} options - Options d'affichage
 */
export const showSuccessToast = (message, options = {}) => {
  const {
    title = 'Succès',
    duration = 3000,
    position = 'top'
  } = options;

  Toast.show({
    type: 'success',
    text1: title,
    text2: message,
    visibilityTime: duration,
    position: position,
    topOffset: 60,
    bottomOffset: 40,
  });
};

/**
 * 💡 Affiche une notification d'information
 * @param {string} message - Message d'information
 * @param {Object} options - Options d'affichage
 */
export const showInfoToast = (message, options = {}) => {
  const {
    title = 'Information',
    duration = 3000,
    position = 'top'
  } = options;

  Toast.show({
    type: 'info',
    text1: title,
    text2: message,
    visibilityTime: duration,
    position: position,
    topOffset: 60,
    bottomOffset: 40,
  });
};
