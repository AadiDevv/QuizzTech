# ⚙️ Backend (FastAPI + Neon)

Ce dossier contient l'API backend pour l'application, construite avec **FastAPI**. L'API fournit des endpoints pour l'authentification, la gestion des questions, des utilisateurs, des réponses et des scores.

---

## 🧪 Stack technique

- ⚡ [FastAPI](https://fastapi.tiangolo.com/)
- 🐍 Python 3.11+
- 🐘 PostgreSQL (via [Neon](https://neon.tech/))
- 🔐 Authentification JWT
- 📦 Pydantic, SQLAlchemy
- 🧪 **Pytest** pour les tests unitaires
- 🐳 Docker (pour le backend uniquement)

---

## ⚙️ Lancement avec Docker Compose

### 1. Crée un fichier `.env`

> Exemple `.env` :

```env
QUIZ_API_KEY=xxxxxxxxxx
DB_URL=postgresql+psycopg2://<user>:<password>@<host>/<db_name>?sslmode=require
```

## ⚙️ Lancement des tests unitaires

### 🚀 Exécuter les tests depuis le conteneur Docker

#### 1. Lister les conteneurs actifs

Cela permet d’identifier le nom exact de ton conteneur Docker :

```bash
docker ps
```

#### 2. Accéder au conteneur (ex. quizztech-backend est un nom d'exemple)

```bash
docker exec -it quizztech-backend sh
```

#### 3. Naviguer dans le dossier de l’application

```bash
cd src
```

#### 4. Lancer les tests avec Pytest

```bash
pytest -s --log-cli-level=INFO
```

#### -s : affiche les print() et les logs

#### --log-cli-level=INFO : affiche les logs à partir du niveau INFO

