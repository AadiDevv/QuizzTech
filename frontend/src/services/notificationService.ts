// 🔔 Service de notifications pour les utilisateurs
import { Alert } from 'react-native';
import { AppError, ErrorType } from '../types';

export class NotificationService {
  /**
   * 🚨 Affiche une erreur avec style approprié
   */
  static showError(appError: AppError, context?: string): void {
    const title = this.getErrorTitle(appError.type);
    const message = this.formatErrorMessage(appError);
    
    console.error(`🔔 Notification Error [${appError.type}]:`, {
      context,
      message: appError.message,
      statusCode: appError.statusCode
    });

    Alert.alert(title, message, [
      { 
        text: 'OK', 
        style: 'default'
      }
    ]);
  }

  /**
   * ✅ Affiche un succès 
   */
  static showSuccess(title: string, message: string, onPress?: () => void): void {
    console.log(`🔔 Notification Success:`, { title, message });
    
    Alert.alert(title, message, [
      { 
        text: 'OK', 
        style: 'default',
        onPress 
      }
    ]);
  }

  /**
   * ⚠️ Affiche un avertissement
   */
  static showWarning(title: string, message: string): void {
    console.warn(`🔔 Notification Warning:`, { title, message });
    
    Alert.alert(title, message, [
      { 
        text: 'Compris', 
        style: 'default'
      }
    ]);
  }

  /**
   * ❓ Affiche une confirmation
   */
  static showConfirmation(
    title: string, 
    message: string, 
    onConfirm: () => void,
    onCancel?: () => void
  ): void {
    Alert.alert(title, message, [
      { 
        text: 'Annuler', 
        style: 'cancel',
        onPress: onCancel
      },
      { 
        text: 'Confirmer', 
        style: 'default',
        onPress: onConfirm
      }
    ]);
  }

  /**
   * 🎯 Titre selon le type d'erreur
   */
  private static getErrorTitle(errorType: ErrorType): string {
    switch (errorType) {
      case ErrorType.NETWORK:
        return 'Problème de connexion';
      case ErrorType.AUTHENTICATION:
        return 'Erreur de connexion';
      case ErrorType.AUTHORIZATION:
        return 'Accès refusé';
      case ErrorType.VALIDATION:
        return 'Données invalides';
      case ErrorType.SERVER:
        return 'Erreur serveur';
      default:
        return 'Erreur';
    }
  }

  /**
   * 📝 Formate le message d'erreur pour l'utilisateur
   */
  private static formatErrorMessage(appError: AppError): string {
    let message = appError.message;

    // Ajouter des conseils selon le type d'erreur
    switch (appError.type) {
      case ErrorType.NETWORK:
        message += '\n\n💡 Vérifiez votre connexion internet et réessayez.';
        break;
      case ErrorType.AUTHENTICATION:
        message += '\n\n💡 Vérifiez vos identifiants.';
        break;
      case ErrorType.SERVER:
        message += '\n\n💡 Réessayez dans quelques minutes.';
        break;
      case ErrorType.VALIDATION:
        // Le message du backend est déjà explicite
        break;
    }

    return message;
  }

  /**
   * 🚀 Notification de démarrage/loading
   */
  static showLoading(message: string = 'Chargement...'): void {
    console.log(`🔔 Loading:`, message);
    // Pour un vrai loading, on pourrait utiliser un modal ou toast
    // Ici on log juste pour le debug
  }
}
