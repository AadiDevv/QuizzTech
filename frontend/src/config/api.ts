// 🌍 Configuration API unifiée pour toute l'application
export const API_CONFIG = {
  // Utilise la variable d'environnement ou fallback sur IP actuelle
  baseURL: process.env.EXPO_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  timeout: 10000,
};

// 🔍 DEBUG - Afficher la configuration au démarrage
console.log('🌍 Configuration API chargée:');
console.log('  - Variable env:', process.env.EXPO_PUBLIC_API_BASE_URL);  
console.log('  - URL utilisée:', API_CONFIG.baseURL);

// 📝 Helper pour construire les URLs d'API
export const buildApiUrl = (endpoint: string): string => {
  // S'assurer que l'endpoint commence par /
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  return `${API_CONFIG.baseURL}${cleanEndpoint}`;
}; 