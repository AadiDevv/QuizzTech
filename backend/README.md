# ⚙️ Backend (FastAPI + Docker)

Ce dossier contient l'API backend pour l'application, construite avec **FastAPI**. L'API fournit des endpoints pour l'authentification, la gestion des questions, des utilisateurs, des réponses et des scores.

---

## 🧪 Stack technique

- ⚡ [FastAPI](https://fastapi.tiangolo.com/)
- 🐍 Python 3.10+
- 🐘 PostgreSQL (via Docker)
- 🔐 Authentification JWT
- 📦 Pydantic, SQLAlchemy
- 🐳 Docker & Docker Compose

---

## ⚙️ Lancement avec Docker Compose

### 1. Crée un fichier `.env`

> Exemple `.env` :

```env
QUIZ_API_KEY=xxxxxxx
```

### Depuis le dossier backend/

```
docker-compose up --build
```

L’API FastAPI sera disponible sur :
👉 http://localhost:8000
