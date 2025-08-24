import { api } from './apiClient';
import { LoginRequest, RegisterRequest, AuthResponse, User } from '../types';

/**
 * 🔐 Service d'authentification utilisant le nouveau système de gestion d'erreurs
 * Toutes les erreurs sont automatiquement gérées et affichées via toast
 */

class NewAuthService {
  /**
   * 🔑 Connexion utilisateur
   * @param email - Email de l'utilisateur
   * @param password - Mot de passe
   * @returns Données utilisateur et token
   */
  async login(email: string, password: string): Promise<AuthResponse> {
    try {
      // Le client API gère automatiquement les erreurs et affiche les toasts
      const response = await api.login(email, password);
      return response;
    } catch (error) {
      // L'erreur a déjà été traitée par le client API
      // On re-lance pour permettre la gestion dans le composant si nécessaire
      throw error;
    }
  }

  /**
   * 📝 Inscription utilisateur
   * @param userData - Données d'inscription
   * @returns Données utilisateur
   */
  async register(userData: RegisterRequest): Promise<AuthResponse> {
    try {
      // Le client API gère automatiquement les erreurs et affiche les toasts
      const response = await api.register(userData);
      return response;
    } catch (error) {
      // L'erreur a déjà été traitée par le client API
      throw error;
    }
  }

  /**
   * 🚪 Déconnexion
   */
  async logout(): Promise<void> {
    try {
      await api.logout();
    } catch (error) {
      console.warn('Erreur lors de la déconnexion:', error);
      // Pas grave, on peut continuer
    }
  }

  /**
   * 👤 Récupérer le profil utilisateur
   * @returns Données du profil
   */
  async getProfile(): Promise<User> {
    try {
      return await api.getProfile();
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🔄 Mettre à jour le profil
   * @param userData - Nouvelles données utilisateur
   * @returns Profil mis à jour
   */
  async updateProfile(userData: Partial<User>): Promise<User> {
    try {
      return await api.updateProfile(userData);
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🔍 Vérifier si l'utilisateur est connecté
   * @returns True si connecté
   */
  async isAuthenticated(): Promise<boolean> {
    return await api.isAuthenticated();
  }
}

// Export de l'instance
export const newAuthService = new NewAuthService();

// Export par défaut
export default newAuthService;
