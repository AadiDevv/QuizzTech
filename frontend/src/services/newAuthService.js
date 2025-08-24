import { api } from './apiClient';

/**
 * 🔐 Service d'authentification utilisant le nouveau système de gestion d'erreurs
 * Toutes les erreurs sont automatiquement gérées et affichées via toast
 */

class NewAuthService {
  /**
   * 🔑 Connexion utilisateur
   * @param {string} email - Email de l'utilisateur
   * @param {string} password - Mot de passe
   * @returns {Promise<Object>} - Données utilisateur et token
   */
  async login(email, password) {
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
   * @param {Object} userData - Données d'inscription
   * @param {string} userData.username - Nom d'utilisateur
   * @param {string} userData.email - Email
   * @param {string} userData.password - Mot de passe
   * @param {string} userData.confirmPassword - Confirmation du mot de passe
   * @returns {Promise<Object>} - Données utilisateur
   */
  async register(userData) {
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
  async logout() {
    try {
      await api.logout();
    } catch (error) {
      console.warn('Erreur lors de la déconnexion:', error);
      // Pas grave, on peut continuer
    }
  }

  /**
   * 👤 Récupérer le profil utilisateur
   * @returns {Promise<Object>} - Données du profil
   */
  async getProfile() {
    try {
      return await api.getProfile();
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🔄 Mettre à jour le profil
   * @param {Object} userData - Nouvelles données utilisateur
   * @returns {Promise<Object>} - Profil mis à jour
   */
  async updateProfile(userData) {
    try {
      return await api.updateProfile(userData);
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🔍 Vérifier si l'utilisateur est connecté
   * @returns {Promise<boolean>} - True si connecté
   */
  async isAuthenticated() {
    return await api.isAuthenticated();
  }
}

// Export de l'instance
export const newAuthService = new NewAuthService();

// Export par défaut
export default newAuthService;
