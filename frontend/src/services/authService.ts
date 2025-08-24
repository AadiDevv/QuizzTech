import { LoginRequest, RegisterRequest, AuthResponse } from '../types';
import { buildApiUrl } from '../config/api';

export class ApiException extends Error {
  public statusCode: number;
  public details: any;

  constructor(message: string, statusCode: number, details?: any) {
    super(message);
    this.statusCode = statusCode;
    this.details = details;
    this.name = 'ApiException';
  }
}

class AuthService {
  private async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    try {
      console.log(`🌐 API Request: ${buildApiUrl(endpoint)}`);
      
      const response = await fetch(buildApiUrl(endpoint), {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      let data;
      try {
        data = await response.json();
      } catch (parseError) {
        // Si la réponse n'est pas du JSON
        throw new ApiException(
          'Réponse serveur invalide',
          response.status,
          { parseError: parseError.message }
        );
      }

      if (!response.ok) {
        console.error(`❌ API Error ${response.status}:`, data);
        
        // 🎯 Extraction intelligente du message selon le format backend
        let errorMessage = `Erreur HTTP ${response.status}`;
        
        if (data.detail) {
          if (Array.isArray(data.detail)) {
            // 422 - Erreurs de validation (array)
            errorMessage = data.detail[0]?.msg || 'Erreur de validation';
          } else if (typeof data.detail === 'string') {
            // 400 - Erreurs métier (string)
            errorMessage = data.detail;
          }
        } else if (data.message) {
          errorMessage = data.message;
        }
        
        throw new ApiException(errorMessage, response.status, data);
      }

      console.log(`✅ API Success:`, data);
      return data;
      
    } catch (error) {
      // Si c'est déjà une ApiException, on la relance
      if (error instanceof ApiException) {
        throw error;
      }
      
      // Erreurs de réseau (fetch failed, timeout, etc.)
      console.error('🌐 Network Error:', error);
      throw new ApiException(
        'Problème de connexion réseau',
        0,
        { originalError: error.message, type: 'NETWORK_ERROR' }
      );
    }
  }

  /**
   * 🔐 Connexion utilisateur - le backend gère toute la logique
   */
  async login(email: string, password: string): Promise<AuthResponse> {
    const body = { email, password };
    
    return this.makeRequest<AuthResponse>('/users/login', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  /**
   * 📝 Inscription utilisateur - le backend gère toute la logique
   */
  async register(userData: RegisterRequest): Promise<AuthResponse> {
    return this.makeRequest<AuthResponse>('/users/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  // Pour plus tard - appels authentifiés
  async makeAuthenticatedRequest<T>(
    endpoint: string,
    token: string,
    options: RequestInit = {}
  ): Promise<T> {
    return this.makeRequest<T>(endpoint, {
      ...options,
      headers: {
        ...options.headers,
        'Authorization': `Bearer ${token}`,
      },
    });
  }
}

export const authService = new AuthService();