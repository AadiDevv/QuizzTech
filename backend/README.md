# 🎯 QuizTech Backend - API FastAPI

API backend pour application de quiz avec authentification JWT, développée avec **FastAPI** et une architecture Clean Architecture.
### 🧪 Stack Technique

- **⚡ Framework** : [FastAPI](https://fastapi.tiangolo.com/) 0.116.1
- **🐍 Python** : 3.11+
- **🗄️ ORM** : Tortoise ORM avec AsyncPG
- **🐘 Base de données** : PostgreSQL (via [Neon](https://neon.tech/))
- **🔐 Authentification** : JWT avec python-jose
- **📋 Validation** : Pydantic v2
- **🧪 Tests** : Pytest avec couverture
- **🐳 Conteneurisation** : Docker & Docker Compose
- **🚀 Déploiement** : Railway (production)

---
# 🚀 Guide de Démarrage Rapide
### 1️⃣ Prérequis :

- **🐳 Docker** : Version 20.0+ ([Installer Docker](https://docs.docker.com/get-docker/))
- **🔧 Docker Compose** : Inclus avec Docker Desktop
- **💻 Git** : Pour cloner le repository
- **🌐 Connexion Internet** : Pour télécharger les dépendances

Exemple :
```bash
# Vérifier Docker
docker --version

# Vérifier Docker Compose
docker-compose --version
# ou
docker compose version

# Vérifier Git
git --version
```





### 2️⃣ Setup

```bash
git clone <votre-repository>
cd backend

# Configuration complète en une commande
./setup.sh
```

**Le script fait maintenant :**
- ✅ Vérification des prérequis Docker
- ✅ **Libération automatique du port 8000** si occupé
- ✅ Création du fichier `.env` avec config de démo
- ✅ Construction et démarrage des conteneurs
- ✅ **Vérification réelle du démarrage** (health check)
- ✅ **Tests des endpoints** principaux
- ✅ **Diagnostic en cas d'échec** avec logs détaillés


### 🌐 URLs Importantes

Après le démarrage, l'application est accessible sur :

- **🏠 API** : http://localhost:8000
- **📚 Documentation interactive** : http://localhost:8000/docs  
- **🔍 Health check** : http://localhost:8000/health
- **📊 Redoc** : http://localhost:8000/redoc

---

# 🏗️ Architecture du Projet

Le projet suit une **Clean Architecture** avec séparation claire des responsabilités :

```
src/
├── 📁 domain/              # Entités métier et règles de gestion
│   ├── entities/           # Objets métier principaux
│   └── value_objects/      # Objets valeur (constantes, configurations)
│
├── 📁 application/         # Logique applicative
│   ├── dtos/              # Data Transfer Objects (validation)
│   ├── interfaces/        # Contrats d'interface (ports)
│   └── usecases/          # Cas d'usage métier
│
├── 📁 infrastructure/     # Implémentations techniques
│   ├── auth/              # Services d'authentification JWT
│   ├── models/            # Modèles de base de données (Tortoise ORM)
│   ├── repositories/      # Implémentations des repositories
│   │   ├── database/      # Accès base de données
│   │   └── external/      # APIs externes (QuizAPI)
│   └── database_config.py # Configuration BDD
│
├── 📁 presentation/       # Couche de présentation
│   ├── controllers/       # Logique de contrôle des endpoints
│   ├── middleware/        # Middleware d'authentification
│   └── schemas/          # Schémas de validation Pydantic
│
└── main.py               # Point d'entrée FastAPI
```



### Docker Compose (Manuel)

```bash
# Démarrage
docker-compose up -d --build

# Logs
docker-compose logs -f

# Tests dans le conteneur
docker-compose exec api pytest -v

# Arrêt
docker-compose down
```

### 🔒 Sécurité

- ✅ **Configuration de démo** : Valeurs partagées intentionnellement pour les tests
- ✅ **Infrastructure existante** : Réutilisation de l'environnement de développement
- ✅ **Isolation** : Environnement séparé pour les démonstrations
- ⚠️ **Production** : Utilisez vos propres variables en production

---

