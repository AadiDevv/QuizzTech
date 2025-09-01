# 🧠 Tech Quiz App

Application mobile permettant aux candidats de répondre à des questions techniques classées par thème, niveau et catégorie. Conçue pour aider les recruteurs à évaluer rapidement les compétences techniques.

---

## 🚀 Fonctionnalités

- 📱 Application mobile multiplateforme (iOS & Android)
- ⚡ API rapide et moderne en FastAPI
- 🧑‍💼 Authentification des utilisateurs (candidats & recruteurs)
- ❓ Système de questions techniques classées par thème
- 📊 Résultats et scores enregistrés par utilisateur
- 🔐 Sécurité JWT (backend)
- 🌐 Appels API sécurisés entre frontend et backend avec les gars et fille 

---

## 🚀 Commande rapide de push Git

Pour faciliter vos commits et pushs, vous pouvez utiliser le script suivant :

```bash
./gitpush.sh "votre_message_de_commit"
```

- Remplacez `votre_message_de_commit` par un message décrivant vos modifications.
- Ce script ajoute, commit et push automatiquement vos changements sur la branche courante.

## 🛠️ Setup pour nouveaux développeurs

### Option 1 : Setup automatique (Recommandé)
```bash
./setup.sh
```

### Option 2 : Setup manuel
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp env.example .env
# Configurer .env avec vos variables
```

### Lancer l'API
```bash
cd backend
source venv/bin/activate
uvicorn src.main:app --reload
```

---


