import Toast from 'react-native-toast-message';
import { ErrorType, AppError } from '../types';

/**
 * 🎯 Utilitaires pour la gestion centralisée des erreurs
 * Supporte les formats d'erreurs complexes du backend
 */

/**
 * Interface pour les erreurs de validation FastAPI (format 422)
 */
interface ValidationErrorDetail {
  type: string;
  loc: string[];
  msg: string;
  ctx?: {
    reason?: string;
  };
}

interface FastAPIValidationError {
  detail: ValidationErrorDetail[];
}

/**
 * Interface pour les erreurs métier (format 400)
 */
interface BusinessError {
  detail: string;
}

/**
 * Interface pour les réponses d'erreur génériques
 */
interface GenericErrorResponse {
  message?: string;
  detail?: string | ValidationErrorDetail[];
}

/**
 * Interface pour les erreurs axios
 */
interface AxiosError extends Error {
  response?: {
    status: number;
    data: GenericErrorResponse;
  };
  code?: string;
}

/**
 * Options pour l'affichage des toasts
 */
interface ToastOptions {
  title?: string;
  duration?: number;
  position?: 'top' | 'bottom';
}

/**
 * Configuration pour les différents types de toasts
 */
interface ToastConfig {
  type: 'success' | 'error' | 'info' | 'warning';
  text1: string;
  backgroundColor: string;
}

/**
 * 🔍 Parse une erreur backend selon les différents formats possibles
 * @param error - L'erreur à parser
 * @param context - Le contexte où l'erreur s'est produite (pour les logs)
 * @returns Erreur normalisée
 */
export const parseApiError = (error: unknown, context: string = 'API'): AppError => {
  console.log(`🔍 [${context}] Parsing error:`, error);

  // Structure de base de l'erreur normalisée
  const parsedError: AppError = {
    type: ErrorType.UNKNOWN,
    message: 'Une erreur inattendue s\'est produite',
    details: null,
    statusCode: undefined,
    originalError: error
  };

  try {
    // 🌐 Erreur réseau (pas de réponse serveur)
    if (error instanceof Error && (
      error.message.includes('Network request failed') ||
      error.message.includes('fetch') ||
      ('code' in error && error.code === 'NETWORK_ERROR') ||
      !('response' in error)
    )) {
      parsedError.type = ErrorType.NETWORK;
      parsedError.message = 'Problème de connexion réseau. Vérifiez votre connexion internet.';
      return parsedError;
    }

    // 📡 Erreur avec réponse du serveur (axios error)
    const axiosError = error as AxiosError;
    const response = axiosError.response;
    const data = response?.data;
    
    if (response) {
      parsedError.statusCode = response.status;
    }

    // 🎯 Parse selon le format de l'erreur backend
    if (data && data.detail) {
      
      // Format 422 - Erreurs de validation (tableau d'objets)
      if (Array.isArray(data.detail)) {
        parsedError.type = ErrorType.VALIDATION;
        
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
        parsedError.type = ErrorType.SERVER;
        parsedError.message = data.detail;
      }
    } 
    // Format alternatif avec 'message'
    else if (data && data.message) {
      parsedError.type = ErrorType.SERVER;
      parsedError.message = data.message;
    }
    // Erreur avec status code mais sans format standard
    else if (response?.status) {
      switch (response.status) {
        case 401:
          parsedError.type = ErrorType.AUTHENTICATION;
          parsedError.message = 'Identifiants incorrects ou session expirée';
          break;
        case 403:
          parsedError.type = ErrorType.AUTHENTICATION;
          parsedError.message = 'Accès non autorisé';
          break;
        case 404:
          parsedError.type = ErrorType.SERVER;
          parsedError.message = 'Ressource non trouvée';
          break;
        case 500:
          parsedError.type = ErrorType.SERVER;
          parsedError.message = 'Erreur interne du serveur';
          break;
        default:
          parsedError.type = ErrorType.SERVER;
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
 * @param parsedError - Erreur parsée
 * @param options - Options d'affichage
 */
export const showErrorToast = (parsedError: AppError, options: ToastOptions = {}): void => {
  const {
    title = 'Erreur',
    duration = 4000,
    position = 'top'
  } = options;

  // Couleurs selon le type d'erreur
  const toastConfig: Record<ErrorType, ToastConfig> = {
    [ErrorType.NETWORK]: {
      type: 'error',
      text1: '🌐 Problème de connexion',
      backgroundColor: '#FF6B6B',
    },
    [ErrorType.VALIDATION]: {
      type: 'error',
      text1: '⚠️ Données invalides',
      backgroundColor: '#FF8E53',
    },
    [ErrorType.AUTHENTICATION]: {
      type: 'error',
      text1: '🔐 Authentification',
      backgroundColor: '#FF6B6B',
    },
    [ErrorType.AUTHORIZATION]: {
      type: 'error',
      text1: '🚫 Autorisation',
      backgroundColor: '#FF6B6B',
    },
    [ErrorType.SERVER]: {
      type: 'error',
      text1: title,
      backgroundColor: '#FF6B6B',
    },
    [ErrorType.UNKNOWN]: {
      type: 'error',
      text1: '❌ Erreur inconnue',
      backgroundColor: '#FF6B6B',
    }
  };

  const config = toastConfig[parsedError.type] || toastConfig[ErrorType.UNKNOWN];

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
 * @param parsedError - Erreur parsée
 * @param context - Contexte de l'erreur
 */
export const logError = (parsedError: AppError, context: string = 'APP'): void => {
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
 * @param error - L'erreur originale
 * @param context - Le contexte
 * @param toastOptions - Options pour le toast
 */
export const handleError = (
  error: unknown, 
  context: string = 'APP', 
  toastOptions: ToastOptions = {}
): AppError => {
  const parsedError = parseApiError(error, context);
  logError(parsedError, context);
  showErrorToast(parsedError, toastOptions);
  return parsedError;
};

/**
 * 🎉 Affiche une notification de succès
 * @param message - Message de succès
 * @param options - Options d'affichage
 */
export const showSuccessToast = (message: string, options: ToastOptions = {}): void => {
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
 * @param message - Message d'information
 * @param options - Options d'affichage
 */
export const showInfoToast = (message: string, options: ToastOptions = {}): void => {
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

/**
 * ⚠️ Affiche une notification d'avertissement
 * @param message - Message d'avertissement
 * @param options - Options d'affichage
 */
export const showWarningToast = (message: string, options: ToastOptions = {}): void => {
  const {
    title = 'Avertissement',
    duration = 3000,
    position = 'top'
  } = options;

  Toast.show({
    type: 'warning',
    text1: title,
    text2: message,
    visibilityTime: duration,
    position: position,
    topOffset: 60,
    bottomOffset: 40,
  });
};
