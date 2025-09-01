# 🚀 Guide de Déploiement Railway

Ce guide vous accompagne pour déployer votre backend FastAPI sur Railway.

## 📋 Prérequis

- Compte Railway (gratuit)
- Projet Git connecté à Railway
- Base de données PostgreSQL (Neon ou Railway)

## 🔧 Configuration Railway

### 1. Connexion à Railway

```bash
# Installer Railway CLI (optionnel)
npm install -g @railway/cli

# Se connecter à Railway
railway login
```

### 2. Initialisation du projet

```bash
# Dans le dossier racine de votre projet
railway init
```

### 3. Configuration de la base de données

#### Option A : Utiliser Neon (Recommandé)
Si vous avez déjà une base de données Neon, configurez simplement la variable `DB_URL` :

```bash
# Dans l'interface Railway, ajoutez la variable :
DB_URL=postgresql+psycopg2://<user>:<password>@<host>/<db_name>?sslmode=require
```

#### Option B : Ajouter une base de données Railway
```bash
# Ajouter un service PostgreSQL
railway add
# Sélectionner "PostgreSQL"
```

## ⚙️ Variables d'environnement

### Variables obligatoires à configurer dans Railway :

1. **JWT_SECRET_KEY** : Clé secrète pour les tokens JWT
   ```
   JWT_SECRET_KEY=votre-cle-secrete-tres-longue-et-complexe
   ```

2. **JWT_EXPIRE_MINUTES** : Durée de validité des tokens
   ```
   JWT_EXPIRE_MINUTES=30
   ```

3. **QUIZ_API_KEY** : Clé API pour les quiz (optionnel)
   ```
   QUIZ_API_KEY=votre-cle-api-quiz
   ```

### Variables automatiques Railway :

- **DATABASE_URL** : Fournie automatiquement par Railway (si vous ajoutez une DB Railway)
- **PORT** : Port d'écoute (géré automatiquement)

### Variables pour Neon :

- **DB_URL** : URL de connexion Neon (à configurer manuellement)

## 🚀 Déploiement

### 1. Push du code

```bash
# Pousser votre code sur Railway
railway up
```

### 2. Vérification du déploiement

```bash
# Voir les logs en temps réel
railway logs

# Vérifier le statut
railway status
```

### 3. Accès à l'application

```bash
# Ouvrir l'application dans le navigateur
railway open
```

## 🔍 Vérification du déploiement

### Endpoints de test :

1. **Health Check** : `GET /health`
2. **Documentation API** : `GET /docs`
3. **Endpoint racine** : `GET /`

### Logs de vérification :

```bash
# Voir les logs de démarrage
railway logs --tail

# Vérifier les migrations
railway logs | grep "migration"
```

## 🛠️ Dépannage

### Problèmes courants :

1. **Erreur de migration** :
   - Vérifier que `DATABASE_URL` est définie
   - Vérifier les logs de migration

2. **Erreur de port** :
   - Railway gère automatiquement le port
   - Vérifier que l'application écoute sur `0.0.0.0`

3. **Erreur de dépendances** :
   - Vérifier que `requirements.txt` est à jour
   - Rebuilder l'image Docker

### Commandes utiles :

```bash
# Rebuilder l'application
railway up --build

# Redémarrer le service
railway restart

# Voir les variables d'environnement
railway variables

# Accéder au shell du conteneur
railway shell
```

## 🔐 Sécurité en Production

### Variables à changer en production :

1. **JWT_SECRET_KEY** : Utiliser une clé forte et unique
2. **CORS_ORIGINS** : Limiter aux domaines autorisés
3. **Logs** : Configurer les logs de sécurité

### Recommandations :

- Activer HTTPS (automatique sur Railway)
- Configurer les backups de base de données
- Monitorer les performances

## 📊 Monitoring

### Métriques disponibles :

- Temps de réponse
- Taux d'erreur
- Utilisation des ressources
- Logs d'application

### Alertes :

- Configurer des alertes sur les erreurs
- Monitorer l'utilisation de la base de données
- Surveiller les tentatives d'authentification

## 🔄 Mises à jour

### Processus de mise à jour :

1. Modifier le code localement
2. Tester en local
3. Pousser sur Railway : `railway up`
4. Vérifier le déploiement
5. Tester les endpoints critiques

### Rollback :

```bash
# Revenir à une version précédente
railway rollback
```

## 📞 Support

- **Documentation Railway** : https://docs.railway.app/
- **Logs d'erreur** : `railway logs --error`
- **Statut Railway** : https://status.railway.app/

---

✅ **Votre backend est maintenant prêt pour le déploiement sur Railway !**
