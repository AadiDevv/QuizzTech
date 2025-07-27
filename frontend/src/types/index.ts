// Types utilisateur
export interface User {
    id: number;
    username: string;
    email: string;
    created_at?: string;
  }
  
  // Types authentification
  export interface LoginRequest {
    email: string;
    password: string;
  }
  
  export interface RegisterRequest {
    username: string;
    email: string;
    password: string;
  }
  
  export interface AuthResponse {
    user: User;
    access_token: string;
  }
  // Types d'erreurs API - AJOUTE ÇA
export interface ApiError {
    detail: string;
    code?: string;
  }
  
  export interface ValidationErrors {
    username?: string[];
    email?: string[];
    password?: string[];
    [key: string]: string[] | undefined;
  }
  // Types quiz (basés sur tes endpoints)
  export interface Quiz {
    id: number;
    title: string;
    description?: string;
    category?: string;
    difficulty?: string;
  }
  
  export interface QuizAnswer {
    quiz_id: number;
    answer: string;
    // ajoute les autres champs selon ton backend
  }
  
  // Types pour les erreurs de validation
  export interface ValidationErrors {
    username?: string;
    email?: string;
    password?: string;
    confirmPassword?: string;
    general?: string;
  }
  
  // Types pour les stats
  export interface UserStats {
    total_attempts: number;
    correct_answers: number;
    // ajoute selon tes besoins
  }
  