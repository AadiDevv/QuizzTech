# 🎯 Guide : Gestion des IDs et Tableaux dans le Quiz

## 📋 Vue d'ensemble

Ce guide explique **comment fonctionnent les IDs** dans notre système de quiz et **où se trouve le tableau des questions**.

---

## 🔢 Les 2 types d'IDs

### **1. quiz_id** (UUID) 
```
"0593871d-0e6e-4f9e-9e0a-eab7e92b9ffc"
```
- ✅ **Généré par nous** (UUID unique)
- ✅ **Identifie une session** de quiz
- ✅ **Utilisé pour** récupérer le quiz en mémoire

### **2. question_id** (Index)
```
0, 1, 2, 3, 4, ..., 14
```
- ✅ **Position dans le tableau** (0 à 14 pour 15 questions)
- ✅ **PAS l'ID de QuizAPI.io** 
- ✅ **Utilisé pour** naviguer dans les questions

---

## 📊 Flow des données

### **Étape 1 : Création du quiz**
```python
# 1. QuizAPI.io renvoie 15 questions
questions = [
    {"id": 3466, "question": "...", "answers": {...}},  # Index 0
    {"id": 3467, "question": "...", "answers": {...}},  # Index 1
    {"id": 3468, "question": "...", "answers": {...}},  # Index 2
    # ... 12 autres questions
]

# 2. Stockage en mémoire
self.quiz_sessions["0593871d-..."] = {
    "questions": questions,  # ← LE TABLEAU COMPLET
    "answers": []
}
```

### **Étape 2 : Réponse à une question**
```python
# Frontend envoie
POST /quiz/0593871d-0e6e-4f9e-9e0a-eab7e92b9ffc/answer
{
    "question_id": 0,  # ← INDEX du tableau (première question)
    "user_answer": "A"
}

# Backend traite
quiz_session = self.quiz_sessions["0593871d-..."]
questions = quiz_session["questions"]      # Récupère le tableau
question = questions[0]                    # Prend la première question
```

---

## 🎯 Mapping des IDs

| question_id (notre API) | Index tableau | ID QuizAPI.io | Description |
|--------------------------|---------------|---------------|-------------|
| 0                       | questions[0]  | 3466          | Question 1  |
| 1                       | questions[1]  | 3467          | Question 2  |
| 2                       | questions[2]  | 3468          | Question 3  |
| ...                     | ...           | ...           | ...         |
| 14                      | questions[14] | 3480          | Question 15 |

---

## 💡 Points clés à retenir

### ✅ **Pour le Frontend**
- Utilise `question_id` de **0 à 14** (pas les IDs de l'API)
- Première question = `question_id: 0`
- Dernière question = `question_id: 14`

### ✅ **Pour le Backend**
- Le tableau `questions` est stocké en **mémoire**
- Accès par index : `questions[question_id]`
- Les vrais IDs de QuizAPI.io sont **conservés mais non utilisés**

### ✅ **Stockage**
```python
quiz_sessions = {
    "quiz_id_1": {
        "questions": [15 questions],  # ← Tableau principal
        "answers": [réponses_user]
    },
    "quiz_id_2": {
        "questions": [15 autres questions],
        "answers": []
    }
}
```

---

## 🧪 Exemple pratique

### **1. Créer un quiz**
```http
GET /quiz?category=Docker&difficulty=Easy
```
**Réponse :**
```json
{
    "quiz_id": "abc123...",
    "questions": [
        {"id": 3466, "question": "...", "answers": {...}},  // Index 0
        {"id": 3467, "question": "...", "answers": {...}}   // Index 1
        // ... 13 autres
    ]
}
```

### **2. Répondre à la première question**
```http
POST /quiz/abc123.../answer
{
    "question_id": 0,  ← Première question (index 0)
    "user_answer": "A"
}
```

### **3. Répondre à la deuxième question**
```http
POST /quiz/abc123.../answer
{
    "question_id": 1,  ← Deuxième question (index 1)
    "user_answer": "B"
}
```

---

## 🔧 Dans le code

### **Stockage** (`create_quiz`)
```python
# questions vient de QuizAPI.io
self.quiz_sessions[quiz_id] = {
    "questions": questions,  # Liste de 15 questions
    "answers": []
}
```

### **Récupération** (`submit_answer`)
```python
quiz_session = self.quiz_sessions[quiz_id]     # Trouve la session
questions = quiz_session["questions"]         # Récupère le tableau
question = questions[question_id]             # Accède par index
```

---

## ❓ FAQ

**Q: Pourquoi pas utiliser les IDs de QuizAPI.io ?**  
R: Plus simple pour le frontend (0,1,2...) et indépendant de l'API externe.

**Q: Que se passe si question_id > 14 ?**  
R: Erreur `"Question invalide"` car on n'a que 15 questions (0 à 14).

**Q: Où sont stockées les réponses ?**  
R: Dans `quiz_sessions[quiz_id]["answers"]` (tableau des réponses).

---

*Guide rapide pour comprendre la logique des IDs dans notre système de quiz !* 🎯 