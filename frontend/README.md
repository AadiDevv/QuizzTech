# Quiztech - Frontend

> Application mobile multiplateforme (Android/iOS/Web) développée avec Expo + React Native. Style unifié avec système de thème centralisé et API consommée via des services dédiés.

[![React Native](https://img.shields.io/badge/React_Native-0.72-blue.svg)](https://reactnative.dev/)
[![Expo](https://img.shields.io/badge/Expo-SDK_49-000020.svg)](https://expo.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-blue.svg)](https://www.typescriptlang.org/)

## 📋 Sommaire

- [Aperçu](#aperçu)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Arborescence](#arborescence)
- [Scripts disponibles](#scripts-disponibles)
- [Architecture](#architecture)
- [Services](#services)
- [Thème & Styles](#thème--styles)
- [Développement](#développement)
- [Dépannage](#dépannage)
- [Contribution](#contribution)
- [Licence](#licence)

## 🎯 Aperçu

Le frontend de Quiztech est une application cross-platform basée sur Expo et React Native, optimisée pour :

- **Multi-plateforme** : Android, iOS et Web depuis une seule base de code
- **Containerisation** : Docker pour un environnement de développement reproductible
- **Architecture modulaire** : Services centralisés pour la logique métier
- **Design system** : Thème unifié et composants réutilisables
- **TypeScript** : Typage fort pour une meilleure maintenabilité

## 🛠 Prérequis

- **Node.js** ≥ 18.0.0
- **npm** ou yarn/pnpm
- **Docker** + Docker Compose
- **Expo CLI** (pour le développement local)
  ```bash
  npm install -g @expo/cli
  ```

## 🚀 Installation

### Avec Docker (Recommandé)

```bash
# Cloner le projet
git clone <repo-url>
cd quizzapp/frontend

# Lancer avec Docker
docker compose up -d --build

# Accéder à l'interface Expo
# Ouvrir http://localhost:19002
```

### Sans Docker

```bash
# Installation des dépendances
npm install

# Démarrer le serveur de développement
npx expo start

# Ou utiliser les scripts spécifiques
npm run web      # Version web
npm run android  # Android (émulateur requis)
npm run ios      # iOS (simulateur macOS requis)
```

## ⚙️ Configuration

Créer un fichier `.env` à la racine du projet :

```env
# Backend API
API_URL=http://localhost:8000
EXPO_PUBLIC_API_URL=http://localhost:8000

# Authentification (optionnel)
EXPO_PUBLIC_API_TOKEN=dev-token-optional

# Notifications Push (si activées)
EXPO_PUBLIC_EXPO_PROJECT_ID=your-expo-project-id
EXPO_PUBLIC_PUSH_NOTIFS_ENABLED=true
```

> **Note** : Utilisez le préfixe `EXPO_PUBLIC_*` pour les variables accessibles côté client. Les données sensibles doivent rester côté backend.

## 📁 Arborescence

```
frontend/
├── .expo/                    # Fichiers générés par Expo
├── src/
│   ├── components/          # Composants UI réutilisables
│   ├── assets/             # Images, fonts, icônes
│   ├── config/             # Configuration (API, constantes)
│   ├── context/            # Contexts React (Auth, Theme...)
│   ├── screens/            # Écrans/Pages de l'application
│   ├── services/           # 🔥 Services API & logique métier
│   ├── styles/             # Système de thème et styles globaux
│   ├── types/              # Types et interfaces TypeScript
│   └── utils/              # Fonctions utilitaires
├── .env                     # Variables d'environnement
├── app.json                 # Configuration Expo
├── App.tsx                  # Point d'entrée de l'application
├── docker-compose.yml       # Configuration Docker
├── Dockerfile              # Image Docker
└── package.json            # Dépendances et scripts
```

## 📜 Scripts disponibles

```json
{
  "scripts": {
    "start": "expo start",
    "android": "expo run:android",
    "ios": "expo run:ios", 
    "web": "expo start --web",
    "lint": "eslint .",
    "lint:fix": "eslint . --fix",
    "typecheck": "tsc --noEmit",
    "test": "jest"
  }
}
```

## 🏗 Architecture

### Organisation du code

- **`screens/`** : Pages de l'application (HomeScreen, QuizScreen, ProfileScreen...)
- **`components/`** : Composants réutilisables (boutons, cartes, headers...)
- **`context/`** : Gestion d'état global (authentification, thème, préférences...)
- **`services/`** : Logique métier et appels API (détaillé ci-dessous)

### Navigation

L'application utilise React Navigation avec une structure hiérarchique claire pour une expérience utilisateur optimale.

## 🔧 Services

Le dossier `src/services/` centralise toute la logique métier et les appels API pour maintenir une séparation claire entre l'UI et la logique applicative.

| Fichier | Responsabilité | Méthodes clés |
|---------|---------------|---------------|
| **`apiClient.ts`** | Client HTTP générique | `get()`, `post()`, `put()`, `delete()` |
| **`authClient.ts`** | Authentification bas-niveau | `login()`, `refreshToken()`, `logout()` |
| **`newAuthService.ts`** | Service d'authentification | `signIn()`, `signOut()`, `getCurrentUser()` |
| **`quiz.ts`** | Types et modèles Quiz | Types: `Question`, `Answer`, `Quiz` |
| **`quizService.ts`** | CRUD Quiz et tentatives | `getQuizzes()`, `submitQuizResults()` |
| **`missionsService.ts`** | Gestion des missions | `getMissions()`, `startMission()` |
| **`statsService.ts`** | Statistiques utilisateur | `getUserStats()`, `getLeaderboard()` |
| **`notificationService.ts`** | Notifications push | `registerForPush()`, `sendLocalNotification()` |
| **`errorService.ts`** | Gestion centralisée des erreurs | `toUserMessage()`, `capture()` |

### Exemple d'utilisation

```typescript
// Dans un écran React
import { quizService } from '../services/quizService';
import { errorService } from '../services/errorService';

const QuizScreen = () => {
  const [quizzes, setQuizzes] = useState([]);
  
  useEffect(() => {
    const loadQuizzes = async () => {
      try {
        const data = await quizService.getQuizzes({ 
          tech: 'react', 
          level: 'beginner' 
        });
        setQuizzes(data);
      } catch (error) {
        const message = errorService.toUserMessage(error);
        Alert.alert('Erreur', message);
      }
    };
    
    loadQuizzes();
  }, []);
  
  // ...
};
```

## 🎨 Thème & Styles

### Système de design centralisé

- **`src/styles/theme.ts`** : Palette de couleurs, typographies, espacements, ombres
- **`src/styles/style.ts`** : Styles globaux et classes utilitaires

### Bonnes pratiques

```typescript
// ✅ Correct - Utiliser le thème
import { theme } from '../styles/theme';

const styles = StyleSheet.create({
  container: {
    backgroundColor: theme.colors.background,
    padding: theme.spacing.medium,
  }
});

// ❌ Éviter - Couleurs en dur
const styles = StyleSheet.create({
  container: {
    backgroundColor: '#FFFFFF', // Non !
    padding: 16, // Non !
  }
});
```

## 💻 Développement

### Workflow de développement

1. **Créer une branche**
   ```bash
   git checkout -b feat/nouvelle-fonctionnalite
   ```

2. **Développement local**
   ```bash
   npm run start        # Lancer Expo
   npm run lint         # Vérifier le code
   npm run typecheck    # Vérifier les types
   ```

3. **Tests**
   - Tests manuels sur Web + Expo Go
   - Vérification responsive sur différentes tailles d'écran

4. **Commit et Push**
   ```bash
   git add .
   git commit -m "feat: ajout écran profil avec intégration statsService"
   git push origin feat/nouvelle-fonctionnalite
   ```

### Conventions

- **Commits** : Utiliser [Conventional Commits](https://conventionalcommits.org/)
  - `feat:` nouvelle fonctionnalité
  - `fix:` correction de bug
  - `refactor:` refactoring de code
  - `docs:` documentation
  - `chore:` tâches de maintenance

- **Code** : 
  - Pas d'appels réseau directs en dehors de `src/services/`
  - Types centralisés dans `src/types/`
  - Toujours utiliser le système de thème
  - Gestion d'erreurs via `errorService.ts`

## 🔧 Dépannage

### Problèmes courants

#### Expo ne démarre pas
```bash
# Nettoyer le cache
rm -rf .expo
expo start -c
```

#### Problèmes de réseau
1. Vérifier `API_URL` dans `.env`
2. S'assurer que le backend est accessible (`/health`, `/docs`)
3. Pour device physique : même réseau Wi-Fi que le serveur

#### Erreur 500 lors de soumission
1. Vérifier le payload dans `submitQuizResults()`
2. Consulter `errorService` pour plus de détails
3. Confirmer la structure attendue côté backend

#### Styles incohérents
- Vérifier l'utilisation du système de thème (`theme.ts`)
- Éviter les valeurs hard-codées

### Logs et debugging

```bash
# Voir les logs Expo
npx expo start --dev-client

# Logs Android
npx react-native log-android

# Logs iOS  
npx react-native log-ios
```

## 🤝 Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. **Fork** le projet
2. **Créer** une branche pour votre fonctionnalité
3. **Commiter** vos changements
4. **Pousser** vers votre branche
5. **Ouvrir** une Pull Request

### Pull Request

Inclure dans votre PR :
- Description claire de la fonctionnalité
- Impacts UI/UX
- Endpoints API utilisés
- Captures d'écran si pertinentes

## 🐛 Support

Pour signaler un bug ou demander de l'aide :

1. **Ouvrir une issue** avec :
   - Étapes de reproduction
   - Logs console Expo
   - Version de l'app / hash de commit
   - Extraits de `.env` (sans les secrets)

2. **Informations utiles** :
   - OS et version
   - Version de Node.js
   - Version d'Expo CLI

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

**Bon développement avec Quiztech ! 🚀**

Pour plus d'informations, consultez la [documentation Expo](https://docs.expo.dev/) et la [documentation React Native](https://reactnative.dev/docs/getting-started).