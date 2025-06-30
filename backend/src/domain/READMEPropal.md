# 🏗️ Dossier Domain - Entités Métier

## 🎯 But du dossier

Ce dossier contient toutes les **entités métier** du projet, c'est-à-dire les objets qui représentent les concepts centraux de notre application (utilisateur, stats, catégories, niveaux, etc.), **décorrélés** de la base de données ou de l'infrastructure technique.

## 📦 Ce qui doit s'y trouver

- ✅ Des classes "pures" (souvent avec `@dataclass`)
- ✅ **Aucune dépendance** à l'ORM, à la DB, à FastAPI, etc.
- ✅ Des méthodes métier (calculs, règles, agrégations) qui concernent l'objet lui-même

## 💼 Exemples de métier géré ici

### 1. 👤 User
- Représente un utilisateur de la plateforme (id, username, email, etc.)
- Peut contenir des méthodes métier simples (ex: vérifier si l'utilisateur est actif, etc.)

### 2. 📊 UserStats
- Représente les statistiques d'un utilisateur pour une catégorie et une difficulté données
- Contient des méthodes de calcul :
  - `ratio_correct_answers()` : calcule le pourcentage de bonnes réponses
  - `average_time_per_quiz()` : temps moyen par quiz
  - `average_time_per_question()` : temps moyen par question

### 3. 🏷️ Types (Category, Difficulty, Level, etc.)
- Représentent les référentiels métier (ex: catégories de quiz, niveaux de difficulté, paliers d'XP)
- Peuvent contenir des méthodes métier si besoin (ex: calcul du facteur XP pour une difficulté)

## ❌ Ce qui NE doit PAS s'y trouver

- 🚫 Pas de code d'accès à la base de données
- 🚫 Pas de dépendance à Tortoise, Pydantic, FastAPI, etc.
- 🚫 Pas de logique d'infrastructure (envoi d'email, accès API externe, etc.)

## 🔧 Exemples d'utilisation métier

```mermaid
graph TD
    A[📈 Calculer la progression d'un utilisateur] --> B[UserStats pour calculer ratios, moyennes, etc.]
    C[📋 Afficher le dashboard] --> D[Agrégation des entités du domaine]
    E[🏆 Attribuer un badge] --> F[Entité Badge + méthode métier de vérification]
```

- **Calculer la progression d'un utilisateur** :  
  → On utilise UserStats pour calculer ratios, moyennes, etc.

- **Afficher le dashboard** :  
  → On agrège les entités du domaine pour fournir les infos au front

- **Attribuer un badge** :  
  → On peut ajouter une entité Badge et une méthode métier pour vérifier si un user remplit les conditions

## 🤔 Pourquoi cette séparation ?

| Avantage | Description |
|----------|-------------|
| 🧪 **Testabilité** | On peut tester la logique métier sans dépendre de la DB |
| 📖 **Lisibilité** | Les règles métier sont centralisées et claires |
| 🚀 **Évolutivité** | On peut faire évoluer le métier sans toucher à l'infra |

## 💡 À retenir

```
📌 Ce dossier = le cœur métier de l'application
📌 On y met tout ce qui fait sens pour le métier, rien d'autre
📌 On ne touche pas à l'infra ici (jamais d'ORM, jamais de DB, jamais de framework web)
```

### 🛣️ Workflow recommandé
1. **Pour toute nouvelle règle métier, commencez ici !**
2. Ensuite, seulement, on connecte au reste (infra, API, etc.)

---

## 📞 Contact

Pour toute question sur la logique métier ou l'ajout d'une nouvelle entité, contactez le **référent domaine** du projet.