# 🐳 Guide Docker - Quiz API

## 📁 Organisation des fichiers

```
backend/
├── Dockerfile              # Pour le développement local
├── Dockerfile.prod         # Pour la production
├── docker-compose.yml      # Compose pour le développement
├── docker-compose.prod.yml # Compose pour la production
└── DOCKER.md              # Ce guide
```

## 🔧 Développement Local

### Commandes disponibles

```bash
# Construire et démarrer en mode développement
docker-compose up --build

# Démarrer en arrière-plan
docker-compose up -d

# Voir les logs
docker-compose logs -f

# Arrêter
docker-compose down
```

### Caractéristiques du mode développement
- ✅ **Hot reload** activé (`--reload`)
- ✅ **Volumes montés** : changements de code en temps réel
- ✅ **Variables d'environnement** : `PYTHON_ENV=development`
- ✅ **Container name** : `quizztech-api-dev`

## 🚀 Production

### Commandes pour la production

```bash
# Construire et démarrer en mode production
docker-compose -f docker-compose.prod.yml up --build

# Démarrer en arrière-plan
docker-compose -f docker-compose.prod.yml up -d

# Voir les logs
docker-compose -f docker-compose.prod.yml logs -f

# Arrêter
docker-compose -f docker-compose.prod.yml down
```

### Caractéristiques du mode production
- ✅ **Performance optimisée** (pas de `--reload`)
- ✅ **Sécurité** : pas de volumes montés
- ✅ **Stabilité** : `restart: always`
- ✅ **Variables d'environnement** : `PYTHON_ENV=production`
- ✅ **Container name** : `quizztech-api-prod`

## 🔀 Commandes Docker directes

### Développement
```bash
# Build
docker build -f Dockerfile -t quizztech-api:dev .

# Run
docker run -p 8000:8000 --env-file .env quizztech-api:dev
```

### Production
```bash
# Build
docker build -f Dockerfile.prod -t quizztech-api:prod .

# Run
docker run -p 8000:8000 --env-file .env quizztech-api:prod
```

## 🌍 Variables d'environnement

Assurez-vous d'avoir un fichier `.env` avec :

```env
QUIZ_API_KEY=votre_cle_api
DB_URL=votre_url_database
# autres variables...
```

## 🔍 Vérification

### Health check
```bash
curl http://localhost:8000/health
```

### API Documentation
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

## 📋 Résumé des différences

| Aspect | Développement | Production |
|--------|---------------|------------|
| **Dockerfile** | `Dockerfile` | `Dockerfile.prod` |
| **Compose** | `docker-compose.yml` | `docker-compose.prod.yml` |
| **Hot reload** | ✅ Activé | ❌ Désactivé |
| **Volumes** | ✅ Code monté | ❌ Pas de volumes |
| **Restart** | `unless-stopped` | `always` |
| **Container** | `quizztech-api-dev` | `quizztech-api-prod` |
| **Env var** | `development` | `production` |

