// Service pour gérer les données des missions
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = 'http://192.168.1.68:8000'; // Même URL que authService

export interface UserStats {
  user_id: number;
  category?: {
    id: number;
    name: string;
    source: string;
    external_id?: number;
    user_attemps_nb?: number;
  };
  difficulty?: {
    id: number;
    name: string;
    xp_factor: number;
    user_attemps_nb?: number;
  };
  total_quizzes: number;
  total_questions: number;
  total_correct_answers: number;
  total_xp: number;
  level_name: string;
  ratio_correct_answers: number;
  performance_rating: string;
  average_time_per_question: number;
  average_time_per_quiz: number;
}

export interface UserQuizAttempt {
  id: number;
  user_id: number;
  category_id: number;
  difficulty_id: number;
  correct_answers: number;
  time_taken_seconds: number;
  xp_earned: number;
  attempted_at: string;
}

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

class MissionsService {
  private async getAuthHeaders() {
    const token = await AsyncStorage.getItem('token');
    return {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
    };
  }

  /**
   * Récupère les statistiques globales de l'utilisateur
   */
  async getUserStats(): Promise<UserStats | null> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_BASE_URL}/users/stats`, {
        method: 'GET',
        headers,
      });

      if (!response.ok) {
        if (response.status === 404) {
          // Aucune statistique trouvée
          return null;
        }
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération des stats:', error);
      throw error;
    }
  }

  /**
   * Récupère toutes les statistiques de l'utilisateur (globales + par catégorie/difficulté)
   */
  async getAllUserStats(): Promise<UserStats[]> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_BASE_URL}/users/stats/all`, {
        method: 'GET',
        headers,
      });

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération de toutes les stats:', error);
      throw error;
    }
  }

  /**
   * Récupère les tentatives de quiz de l'utilisateur
   */
  async getUserAttempts(categoryId?: number): Promise<UserQuizAttempt[]> {
    try {
      const url = new URL(`${API_BASE_URL}/user-attempts/my-attempts`);
      if (categoryId) {
        url.searchParams.append('category_id', categoryId.toString());
      }

      const headers = await this.getAuthHeaders();
      const response = await fetch(url.toString(), {
        method: 'GET',
        headers,
      });

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération des tentatives:', error);
      throw error;
    }
  }

  /**
   * Récupère la liste des catégories disponibles
   */
  async getCategories(): Promise<Category[]> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_BASE_URL}/types/categories`, {
        method: 'GET',
        headers,
      });

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération des catégories:', error);
      throw error;
    }
  }

  /**
   * Récupère la liste des difficultés disponibles
   */
  async getDifficulties(): Promise<Difficulty[]> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_BASE_URL}/types/difficulties`, {
        method: 'GET',
        headers,
      });

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération des difficultés:', error);
      throw error;
    }
  }

  /**
   * Génère un "quiz du jour" basé sur les préférences/stats de l'utilisateur
   * (Logique côté frontend en attendant un endpoint dédié)
   */
  async generateQuizOfTheDay(): Promise<{
    title: string;
    category: string;
    categoryId: number;
    difficulty: string;
    difficultyId: number;
    duration: string;
  } | null> {
    try {
      // Récupérer les catégories et difficultés
      const [categories, difficulties, userStats] = await Promise.all([
        this.getCategories(),
        this.getDifficulties(),
        this.getUserStats(),
      ]);

      if (categories.length === 0 || difficulties.length === 0) {
        return null;
      }

      // Logique simple : choisir une catégorie populaire et une difficulté adaptée
      let selectedCategory = categories[0]; // Par défaut: première catégorie
      let selectedDifficulty = difficulties[0]; // Par défaut: première difficulté

      // Si l'utilisateur a des stats, adapter le choix
      if (userStats) {
        // Choisir une difficulté adaptée au niveau
        if (userStats.total_quizzes > 10 && userStats.ratio_correct_answers > 0.7) {
          // Utilisateur expérimenté → difficulté plus élevée
          selectedDifficulty = difficulties.find(d => d.name === 'Medium') || difficulties[1] || difficulties[0];
        } else if (userStats.total_quizzes > 25 && userStats.ratio_correct_answers > 0.8) {
          // Utilisateur expert → difficulté maximale
          selectedDifficulty = difficulties.find(d => d.name === 'Hard') || difficulties[2] || difficulties[0];
        }
      }

      // Quelques suggestions de quiz populaires
      const popularQuizzes = [
        { title: "Docker - Les Images", category: "Docker" },
        { title: "JavaScript - Les Bases", category: "JavaScript" },
        { title: "Linux - Commandes", category: "Linux" },
        { title: "React - Hooks", category: "React" },
        { title: "Python - Syntax", category: "Python" },
      ];

      // Choisir un quiz en fonction de la catégorie disponible
      const availableQuiz = popularQuizzes.find(quiz => 
        categories.some(cat => cat.name.toLowerCase() === quiz.category.toLowerCase())
      ) || { title: `${selectedCategory.name} - Quiz du jour`, category: selectedCategory.name };

      // Trouver la catégorie correspondante
      selectedCategory = categories.find(cat => 
        cat.name.toLowerCase() === availableQuiz.category.toLowerCase()
      ) || selectedCategory;

      return {
        title: availableQuiz.title,
        category: selectedCategory.name,
        categoryId: selectedCategory.id,
        difficulty: selectedDifficulty.name,
        difficultyId: selectedDifficulty.id,
        duration: "15 min",
      };
    } catch (error) {
      console.error('Erreur lors de la génération du quiz du jour:', error);
      return null;
    }
  }
}

export const missionsService = new MissionsService(); 