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
  // 🚨 Types d'erreurs API - SYSTÈME ROBUSTE
export interface ApiError {
    detail: string;
    code?: string;
    field?: string; // Champ spécifique qui cause l'erreur
  }

  // 🔍 Erreurs de validation FastAPI (format standard)
  export interface FastAPIValidationError {
    detail: Array<{
      loc: string[]; // ["body", "email"] 
      msg: string;   // "field required"
      type: string;  // "value_error.missing"
    }>;
  }

  // 🎯 Erreurs structurées pour le frontend
  export interface FormErrors {
    username?: string;
    email?: string;
    password?: string;
    confirmPassword?: string;
    general?: string;
  }

  // 📊 Types d'erreurs par catégorie
  export enum ErrorType {
    NETWORK = 'NETWORK',
    VALIDATION = 'VALIDATION', 
    AUTHENTICATION = 'AUTHENTICATION',
    AUTHORIZATION = 'AUTHORIZATION',
    SERVER = 'SERVER',
    UNKNOWN = 'UNKNOWN'
  }

  // 🔧 Interface d'erreur complète
  export interface AppError {
    type: ErrorType;
    message: string;
    details?: any;
    statusCode?: number;
    field?: string;
    originalError?: any;
  }

  // 🍞 Types pour les notifications toast
  export interface ToastOptions {
    title?: string;
    duration?: number;
    position?: 'top' | 'bottom';
  }

  // 🌐 Types pour les requêtes API
  export interface ApiRequestOptions {
    showErrorToast?: boolean;
    errorContext?: string;
    toastOptions?: ToastOptions;
    config?: any; // AxiosRequestConfig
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
  

  
  // Types pour les catégories et difficultés
  export interface Category {
    id: number;
    name: string;
    source: string;
    external_id?: number;
    user_attemps_nb?: number;
  }

  export interface Difficulty {
    id: number;
    name: string;
    xp_factor: number;
    user_attemps_nb?: number;
  }

  // Types pour les statistiques (correspondant au backend UserStatsResponseDTO)
  export interface UserStats {
    user_id: number;
    username: string;
    category: Category | null;
    difficulty: Difficulty | null;
    total_quizzes: number;
    total_questions: number;
    total_correct_answers: number;
    total_xp: number;
    level_name: string;
    ratio_correct_answers: number;    // Pourcentage (0-100)
    performance_rating: string;       // "Excellent" | "Bon" | "Moyen" | "À améliorer"
    average_time_per_question: number; // secondes
    average_time_per_quiz: number;     // secondes
  }

  // Types pour les tentatives de quiz
  export interface UserQuizAttempt {
    id: number;
    correct_answers: number;
    time_taken_seconds: number;
    xp_earned: number;
    attempted_at: string;
    category: Category;
    difficulty: Difficulty;
  }
  