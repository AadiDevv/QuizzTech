// 🚨 Service simple de gestion d'erreurs - affiche juste les erreurs du backend
import { ErrorType, AppError } from '../types';

export class ErrorService {
  /**
   * 🔍 Parse une erreur et retourne un message user-friendly
   */
  static parseError(error: any, context?: string): AppError {
    // 🌐 Erreur réseau
    if (error.name === 'TypeError' || error.code === 'NETWORK_ERROR' || !error.statusCode) {
      return {
        type: ErrorType.NETWORK,
        message: 'Problème de connexion. Vérifiez votre réseau.',
        originalError: error
      };
    }

    // 📨 Toutes les autres erreurs : on affiche le message du backend tel quel
    return {
      type: this.getErrorType(error.statusCode),
      message: error.message || error.detail || `Erreur ${error.statusCode}`,
      statusCode: error.statusCode,
      details: error.details,
      originalError: error
    };
  }

  /**
   * 🎯 Détermine le type d'erreur selon le status code
   */
  private static getErrorType(statusCode: number): ErrorType {
    if (statusCode === 401) return ErrorType.AUTHENTICATION;
    if (statusCode === 403) return ErrorType.AUTHORIZATION;
    if (statusCode === 422 || statusCode === 400) return ErrorType.VALIDATION;
    if (statusCode >= 500) return ErrorType.SERVER;
    return ErrorType.UNKNOWN;
  }

  /**
   * 🎨 Retourne un message user-friendly pour l'UI
   */
  static getUserMessage(appError: AppError): string {
    return appError.message;
  }

  /**
   * 🐛 Log les erreurs pour le debugging
   */
  static logError(appError: AppError, context?: string): void {
    console.group(`🚨 Error [${appError.type}] ${context || ''}`);
    console.error('Message:', appError.message);
    console.error('Status:', appError.statusCode);
    console.error('Details:', appError.details);
    console.error('Original:', appError.originalError);
    console.groupEnd();
  }
}
