import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_CONFIG } from '../config/api';
import { UserStats } from '../types';

// modif Hamid: NOUVEAU - Simple gestionnaire d'événements pour le refresh des stats
type StatsEventListener = () => void;
const statsEventListeners: StatsEventListener[] = [];

class StatsService {
  private async getAuthHeaders() {
    const token = await AsyncStorage.getItem('token'); // modif Hamid: CORRIGÉ: 'access_token' → 'token'
    return {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
    };
  }

  // modif Hamid: NOUVEAU - Système d'événements simple
  onStatsUpdated(listener: StatsEventListener) {
    statsEventListeners.push(listener);
    return () => {
      const index = statsEventListeners.indexOf(listener);
      if (index > -1) {
        statsEventListeners.splice(index, 1);
      }
    };
  }

  notifyStatsUpdated() {
    statsEventListeners.forEach(listener => listener());
  }

  /**
   * Récupère les statistiques globales de l'utilisateur (chargement initial)
   */
  async getGlobalStats(): Promise<UserStats | null> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_CONFIG.baseURL}/users/stats`, {
        method: 'GET',
        headers,
      });

      if (response.status === 404) {
        return null; // Aucune statistique trouvée
      }

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Erreur lors de la récupération des stats globales:', error);
      throw error;
    }
  }

  /**
   * Récupère toutes les statistiques (lazy loading - appelé quand l'utilisateur clique)
   */
  async getAllStats(): Promise<UserStats[]> {
    try {
      const headers = await this.getAuthHeaders();
      const response = await fetch(`${API_CONFIG.baseURL}/users/stats/all`, {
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
}

export const statsService = new StatsService(); 