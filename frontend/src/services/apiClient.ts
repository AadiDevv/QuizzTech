import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { API_CONFIG } from '../config/api';
import { handleError, showSuccessToast } from '../utils/ErrorUtils';
import { LoginRequest, RegisterRequest, AuthResponse, User } from '../types';
import AsyncStorage from '@react-native-async-storage/async-storage';

/**
 * 🚀 Client API centralisé avec gestion automatique des erreurs
 * Utilise axios avec intercepteurs pour toutes les requêtes
 */

/**
 * Options pour les requêtes API
 */
interface ApiRequestOptions {
  showErrorToast?: boolean;
  errorContext?: string;
  toastOptions?: {
    title?: string;
    duration?: number;
    position?: 'top' | 'bottom';
  };
  config?: AxiosRequestConfig;
}

/**
 * Configuration par défaut pour les options
 */
const defaultApiOptions: Required<Omit<ApiRequestOptions, 'config'>> & { config: AxiosRequestConfig } = {
  showErrorToast: true,
  errorContext: 'API',
  toastOptions: {},
  config: {}
};

// 📡 Configuration de l'instance axios
const apiClient: AxiosInstance = axios.create({
  baseURL: API_CONFIG.baseURL,
  timeout: API_CONFIG.timeout,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * 🔄 Intercepteur de requête - ajoute le token automatiquement
 */
apiClient.interceptors.request.use(
  async (config) => {
    // Log de la requête en développement
    if (__DEV__) {
      console.log(`🌐 [API] ${config.method?.toUpperCase()} ${config.url}`);
      if (config.data) {
        console.log('📤 Request data:', config.data);
      }
    }

    // Ajouter le token d'authentification si disponible
    try {
      const token = await AsyncStorage.getItem('access_token');
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    } catch (error) {
      console.warn('⚠️ Impossible de récupérer le token:', error);
    }

    return config;
  },
  (error) => {
    console.error('❌ [API] Erreur de configuration de requête:', error);
    return Promise.reject(error);
  }
);

/**
 * 📥 Intercepteur de réponse - gestion automatique des erreurs
 */
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Log de la réponse en développement
    if (__DEV__) {
      console.log(`✅ [API] Response ${response.status}:`, response.data);
    }
    return response;
  },
  (error) => {
    // L'erreur sera gérée par les méthodes qui appellent l'API
    // On la laisse passer pour permettre une gestion personnalisée
    return Promise.reject(error);
  }
);

/**
 * 🎯 Classe ApiClient avec méthodes utilitaires
 */
class ApiClient {
  /**
   * 📡 Méthode générique pour faire des requêtes avec gestion d'erreurs
   * @param config - Configuration axios
   * @param options - Options de gestion d'erreurs
   * @returns Données de la réponse
   */
  async request<T = any>(config: AxiosRequestConfig, options: ApiRequestOptions = {}): Promise<T> {
    const mergedOptions = { ...defaultApiOptions, ...options };

    try {
      const response: AxiosResponse<T> = await apiClient(config);
      return response.data;
    } catch (error) {
      if (mergedOptions.showErrorToast) {
        handleError(error, mergedOptions.errorContext, mergedOptions.toastOptions);
      }
      throw error; // Re-lance l'erreur pour permettre la gestion dans les composants
    }
  }

  /**
   * 🟢 GET Request
   */
  async get<T = any>(url: string, options: ApiRequestOptions = {}): Promise<T> {
    return this.request<T>({
      method: 'GET',
      url,
      ...options.config
    }, options);
  }

  /**
   * 🔵 POST Request
   */
  async post<T = any>(url: string, data?: any, options: ApiRequestOptions = {}): Promise<T> {
    return this.request<T>({
      method: 'POST',
      url,
      data,
      ...options.config
    }, options);
  }

  /**
   * 🟡 PUT Request
   */
  async put<T = any>(url: string, data?: any, options: ApiRequestOptions = {}): Promise<T> {
    return this.request<T>({
      method: 'PUT',
      url,
      data,
      ...options.config
    }, options);
  }

  /**
   * 🟠 PATCH Request
   */
  async patch<T = any>(url: string, data?: any, options: ApiRequestOptions = {}): Promise<T> {
    return this.request<T>({
      method: 'PATCH',
      url,
      data,
      ...options.config
    }, options);
  }

  /**
   * 🔴 DELETE Request
   */
  async delete<T = any>(url: string, options: ApiRequestOptions = {}): Promise<T> {
    return this.request<T>({
      method: 'DELETE',
      url,
      ...options.config
    }, options);
  }

  /**
   * 🔐 Connexion avec gestion d'erreurs et succès
   */
  async login(email: string, password: string): Promise<AuthResponse> {
    try {
      const loginData: LoginRequest = { email, password };
      const response = await this.post<AuthResponse>('/users/login', loginData, {
        errorContext: 'Connexion',
        toastOptions: { title: 'Erreur de connexion' }
      });

      // Stocker le token
      if (response.access_token) {
        await AsyncStorage.setItem('access_token', response.access_token);
      }

      showSuccessToast('Connexion réussie !', { title: '🎉 Bienvenue' });
      return response;
    } catch (error) {
      // L'erreur a déjà été affichée par l'intercepteur
      throw error;
    }
  }

  /**
   * 📝 Inscription avec gestion d'erreurs et succès
   */
  async register(userData: RegisterRequest): Promise<AuthResponse> {
    try {
      const response = await this.post<AuthResponse>('/users/register', userData, {
        errorContext: 'Inscription',
        toastOptions: { title: 'Erreur d\'inscription' }
      });

      showSuccessToast('Compte créé avec succès !', { 
        title: '🎉 Inscription réussie',
        duration: 4000 
      });
      
      return response;
    } catch (error) {
      // L'erreur a déjà été affichée par l'intercepteur
      throw error;
    }
  }

  /**
   * 🚪 Déconnexion
   */
  async logout(): Promise<void> {
    try {
      await AsyncStorage.removeItem('access_token');
      showSuccessToast('Déconnexion réussie', { title: '👋 À bientôt' });
    } catch (error) {
      console.warn('Erreur lors de la déconnexion:', error);
    }
  }

  /**
   * 🔍 Vérifier si l'utilisateur est connecté
   */
  async isAuthenticated(): Promise<boolean> {
    try {
      const token = await AsyncStorage.getItem('access_token');
      return !!token;
    } catch (error) {
      return false;
    }
  }

  /**
   * 👤 Récupérer les informations du profil utilisateur
   */
  async getProfile(): Promise<User> {
    return this.get<User>('/users/profile', {
      errorContext: 'Profil utilisateur',
      toastOptions: { title: 'Erreur de profil' }
    });
  }

  /**
   * 🔄 Mettre à jour le profil utilisateur
   */
  async updateProfile(userData: Partial<User>): Promise<User> {
    try {
      const response = await this.put<User>('/users/profile', userData, {
        errorContext: 'Mise à jour profil',
        toastOptions: { title: 'Erreur de mise à jour' }
      });

      showSuccessToast('Profil mis à jour !', { title: '✅ Succès' });
      return response;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🎯 Méthodes pour les quiz (exemples)
   */
  async getQuizzes(): Promise<any[]> {
    return this.get<any[]>('/quizzes', {
      errorContext: 'Chargement des quiz',
      toastOptions: { title: 'Erreur de chargement' }
    });
  }

  async getQuiz(quizId: number): Promise<any> {
    return this.get<any>(`/quizzes/${quizId}`, {
      errorContext: 'Chargement du quiz',
      toastOptions: { title: 'Quiz introuvable' }
    });
  }

  async submitQuizAnswer(quizId: number, answers: any): Promise<any> {
    try {
      const response = await this.post<any>(`/quizzes/${quizId}/submit`, answers, {
        errorContext: 'Soumission du quiz',
        toastOptions: { title: 'Erreur de soumission' }
      });

      showSuccessToast('Quiz soumis avec succès !', { title: '🏆 Bravo' });
      return response;
    } catch (error) {
      throw error;
    }
  }

  /**
   * 🛠️ Méthodes utilitaires
   */

  /**
   * 🔧 Faire une requête sans gestion automatique d'erreurs
   * (pour les cas où on veut gérer manuellement)
   */
  async rawRequest<T = any>(config: AxiosRequestConfig): Promise<AxiosResponse<T>> {
    return apiClient<T>(config);
  }

  /**
   * 📊 Obtenir les statistiques de l'API (headers, etc.)
   */
  getApiStats(): {
    baseURL: string | undefined;
    timeout: number | undefined;
    defaultHeaders: any;
  } {
    return {
      baseURL: apiClient.defaults.baseURL,
      timeout: apiClient.defaults.timeout,
      defaultHeaders: apiClient.defaults.headers
    };
  }
}

// 🚀 Instance exportée - singleton
export const api = new ApiClient();

// Export des méthodes individuelles pour plus de flexibilité
export const {
  get: apiGet,
  post: apiPost,
  put: apiPut,
  patch: apiPatch,
  delete: apiDelete,
  login: apiLogin,
  register: apiRegister,
  logout: apiLogout,
  getProfile: apiGetProfile,
  updateProfile: apiUpdateProfile
} = api;

// Export par défaut
export default api;
