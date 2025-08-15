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
  