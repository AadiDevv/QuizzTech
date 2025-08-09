import { LoginRequest, RegisterRequest, AuthResponse, ApiError } from '../types';
import { API_CONFIG, buildApiUrl } from '../config/api';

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
      const response = await fetch(buildApiUrl(endpoint), {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      const data = await response.json();

      if (!response.ok) {
        // Gestion des erreurs de validation FastAPI
        if (response.status === 422 && data.detail) {
          throw new ApiException(
            'Données invalides',
            response.status,
            data.detail
          );
        }
        
        throw new ApiException(
          data.detail || data.message || 'Erreur serveur',
          response.status,
          data
        );
      }

      return data;
    } catch (error) {
      if (error instanceof ApiException) {
        throw error;
      }
      
      // Erreurs réseau/connexion
      throw new ApiException(
        'Impossible de contacter le serveur',
        0,
        error
      );
    }
  }

 // Dans authService.ts
 async login(email: string, password: string) {
    console.log('🔍 LOGIN - Email:', email);
    console.log('🔍 LOGIN - Password:', password);
    console.log('🔍 LOGIN - Email type:', typeof email);
    console.log('🔍 LOGIN - Password type:', typeof password);
    
    const body = { email, password };
    console.log('📤 LOGIN - Body complet:', JSON.stringify(body, null, 2));
    
    // ✅ Utilise le même format que register()
    const response = await this.makeRequest('/users/login', {
      method: 'POST',
      body: JSON.stringify(body),
    });
    return response;
  }
  
  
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