# 🎯 Guide Complet - Gestion Centralisée des Erreurs avec Notifications Toast

## 📋 Vue d'ensemble

Ce système fournit une gestion centralisée des erreurs pour votre application React Native Expo, avec :
- **Interception automatique** des erreurs API
- **Parsing intelligent** des formats d'erreurs backend (422 array + 400 string)
- **Notifications toast élégantes** et non bloquantes
- **Logs structurés** pour le développement
- **Système réutilisable** pour tous les endpoints

## 🏗️ Architecture

```
src/
├── utils/
│   └── ErrorUtils.js          # 🎯 Parsing et affichage des erreurs
├── services/
│   ├── apiClient.js           # 🚀 Client API avec intercepteurs
│   └── newAuthService.js      # 🔐 Service auth modernisé
├── config/
│   └── toastConfig.js         # 🍞 Configuration des toasts
└── components/
    └── ExampleRegisterScreen.jsx # 📝 Exemple d'intégration
```

## 🚀 Installation

### 1. Dépendances installées
```bash
npm install react-native-toast-message axios
```

### 2. Configuration dans App.jsx
```jsx
import Toast from 'react-native-toast-message';
import toastConfig from './src/config/toastConfig';

export default function App() {
  return (
    <AuthProvider>
      <NavigationContainer>
        <AppNavigator />
        <Toast config={toastConfig} />
      </NavigationContainer>
    </AuthProvider>
  );
}
```

## 📖 Utilisation

### 🎯 Utilisation Simple (Recommandée)

```jsx
import { api } from '../services/apiClient';

const MyComponent = () => {
  const handleLogin = async () => {
    try {
      // ✅ Gestion automatique des erreurs et toasts
      const response = await api.login(email, password);
      // Succès automatiquement affiché via toast
    } catch (error) {
      // Erreur déjà affichée via toast automatiquement
      console.log('Connexion échouée');
    }
  };
};
```

### 🔧 Utilisation Avancée

```jsx
import { api } from '../services/apiClient';
import { handleError, showSuccessToast } from '../utils/ErrorUtils';

const MyComponent = () => {
  const handleCustomRequest = async () => {
    try {
      // Options personnalisées
      const response = await api.post('/custom-endpoint', data, {
        errorContext: 'Action personnalisée',
        toastOptions: { 
          title: 'Erreur spécifique',
          duration: 5000 
        }
      });
      
      // Toast de succès personnalisé
      showSuccessToast('Action réussie !', {
        title: '🎉 Parfait',
        duration: 3000
      });
      
    } catch (error) {
      // Gestion personnalisée si nécessaire
      if (error.response?.status === 403) {
        // Logique spécifique pour 403
      }
    }
  };
};
```

### 🛠️ Gestion Manuelle des Erreurs

```jsx
import { handleError, showErrorToast, parseApiError } from '../utils/ErrorUtils';

const MyComponent = () => {
  const handleManualError = async () => {
    try {
      // Requête sans gestion automatique
      const response = await api.rawRequest({ url: '/test' });
    } catch (error) {
      // Parse et affiche manuellement
      const parsedError = parseApiError(error, 'Mon contexte');
      showErrorToast(parsedError, { title: 'Erreur personnalisée' });
    }
  };
};
```

## 🎨 Types d'Erreurs Supportés

### Format 422 - Erreurs de validation (tableau)
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "ctx": {
        "reason": "Format d'email invalide"
      }
    }
  ]
}
```
**Affichage :** "Format d'email invalide"

### Format 400 - Erreurs métier (string)
```json
{
  "detail": "Le nom d'utilisateur doit contenir au moins 3 caractères"
}
```
**Affichage :** "Le nom d'utilisateur doit contenir au moins 3 caractères"

### Erreurs réseau
**Affichage :** "Problème de connexion réseau. Vérifiez votre connexion internet."

## 🍞 Types de Notifications

| Type | Icône | Couleur | Utilisation |
|------|-------|---------|-------------|
| `success` | ✅ | Vert | Actions réussies |
| `error` | ❌ | Rouge | Erreurs diverses |
| `info` | ℹ️ | Bleu | Informations |
| `warning` | ⚠️ | Orange | Avertissements |

## 🔧 API du Client

### Méthodes disponibles
```jsx
import { api } from '../services/apiClient';

// Méthodes HTTP basiques
await api.get('/endpoint');
await api.post('/endpoint', data);
await api.put('/endpoint', data);
await api.patch('/endpoint', data);
await api.delete('/endpoint');

// Méthodes d'authentification
await api.login(email, password);
await api.register(userData);
await api.logout();
await api.getProfile();
await api.updateProfile(data);

// Utilitaires
const isAuth = await api.isAuthenticated();
const stats = api.getApiStats();
```

### Options de configuration
```jsx
const response = await api.post('/endpoint', data, {
  showErrorToast: true,        // Afficher toast d'erreur (défaut: true)
  errorContext: 'Mon action',  // Contexte pour les logs
  toastOptions: {              // Options du toast
    title: 'Titre personnalisé',
    duration: 4000,
    position: 'top'
  },
  config: {                    // Configuration axios
    timeout: 5000,
    headers: { 'Custom': 'header' }
  }
});
```

## 🎯 Exemples Pratiques

### Connexion utilisateur
```jsx
const ConnexionScreen = () => {
  const handleLogin = async () => {
    setLoading(true);
    try {
      const response = await api.login(email, password);
      await login(response.user, response.access_token);
      // Toast de succès automatique
    } catch (error) {
      // Toast d'erreur automatique
    } finally {
      setLoading(false);
    }
  };
};
```

### Inscription avec validation
```jsx
const InscriptionScreen = () => {
  const validateForm = () => {
    if (password !== confirmPassword) {
      showErrorToast({ 
        type: 'VALIDATION', 
        message: 'Les mots de passe ne correspondent pas' 
      }, { title: 'Erreur de validation' });
      return false;
    }
    return true;
  };

  const handleRegister = async () => {
    if (!validateForm()) return;
    
    try {
      await api.register(formData);
      // Redirection après succès
      setTimeout(() => navigation.navigate('Connexion'), 2000);
    } catch (error) {
      // Gestion automatique
    }
  };
};
```

### Quiz avec gestion d'erreurs
```jsx
const QuizScreen = () => {
  const submitAnswers = async () => {
    try {
      const result = await api.post('/quiz/submit', answers, {
        errorContext: 'Soumission Quiz',
        toastOptions: { title: 'Erreur de soumission' }
      });
      
      showSuccessToast(`Score : ${result.score}/20`, {
        title: '🏆 Quiz terminé',
        duration: 5000
      });
    } catch (error) {
      // Gestion automatique
    }
  };
};
```

## 🔍 Debugging

### Logs en développement
```javascript
// Les logs automatiques incluent :
console.log('🌐 [API] POST /users/login');
console.log('📤 Request data:', { email: '...', password: '...' });
console.log('✅ [API] Response 200:', { user: {...}, token: '...' });

// En cas d'erreur :
console.error('🔥 [Connexion] Erreur capturée:', {
  type: 'VALIDATION',
  message: 'Email invalide',
  statusCode: 422,
  details: {...},
  timestamp: '2024-01-15T10:30:00.000Z',
  context: 'Connexion'
});
```

### Test des notifications
```jsx
// Bouton de test (seulement en dev)
{__DEV__ && (
  <TouchableOpacity onPress={() => {
    showSuccessToast('Test réussi !');
    setTimeout(() => {
      showErrorToast({ 
        type: 'NETWORK', 
        message: 'Test d\'erreur réseau' 
      });
    }, 1000);
  }}>
    <Text>Tester les toasts</Text>
  </TouchableOpacity>
)}
```

## 🎨 Personnalisation

### Modifier les couleurs des toasts
```jsx
// src/config/toastConfig.js
const toastConfig = {
  error: ({ text1, text2 }) => (
    <View style={{
      backgroundColor: '#FF6B6B', // ← Changer cette couleur
      borderLeftColor: '#E55656',
      // ... autres styles
    }}>
      {/* Contenu */}
    </View>
  ),
};
```

### Ajouter un nouveau type de toast
```jsx
// Dans ErrorUtils.js
export const showCustomToast = (message, options = {}) => {
  Toast.show({
    type: 'custom',
    text1: 'Mon type personnalisé',
    text2: message,
    ...options
  });
};
```

## 🚀 Migration depuis l'ancien système

### Avant (ancien authService)
```jsx
try {
  const response = await authService.login(email, password);
} catch (rawError) {
  const appError = ErrorService.parseError(rawError, 'Connexion');
  ErrorService.logError(appError, 'ConnexionScreen');
  
  if (appError.type === 'NETWORK') {
    Alert.alert('Problème de connexion', appError.message);
  } else {
    Alert.alert('Erreur', appError.message);
  }
}
```

### Après (nouveau système)
```jsx
try {
  const response = await api.login(email, password);
  // ✅ Gestion automatique !
} catch (error) {
  // ✅ Toast automatique déjà affiché
  console.log('Connexion échouée');
}
```

## 🛡️ Bonnes Pratiques

1. **Utilisez le client API centralisé** pour toutes les requêtes
2. **Laissez le système gérer automatiquement** les erreurs courantes
3. **Personnalisez seulement si nécessaire** avec les options
4. **Testez en développement** avec les boutons de test
5. **Vérifiez les logs** pour débugger les problèmes
6. **Utilisez des contextes descriptifs** pour les logs

## 🎯 Résultat

- ✅ **Erreurs automatiquement interceptées et affichées**
- ✅ **Notifications toast élégantes et non bloquantes**
- ✅ **Logs structurés pour le développement**
- ✅ **Code simplifié dans les composants**
- ✅ **Système réutilisable pour toute l'application**
- ✅ **Support des formats d'erreurs complexes du backend**
