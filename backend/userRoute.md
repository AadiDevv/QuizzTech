# 🔐 Système d'Authentification JWT - Guide Complet

> Implémentation complète d'un système d'authentification JWT avec architecture Clean respectée et entités métier intégrées

## 🏗️ Architecture Clean/Hexagonale ✅

Cette implémentation suit parfaitement l'**architecture Clean/Hexagonale** du projet :

```
📁 Domain/          # Entités métier pures avec logique d'authentification
📁 Application/     # Use cases utilisant les entités (pas de duplication)
📁 Infrastructure/  # Repositories + BDD + JWT Service
📁 Presentation/    # Contrôleurs + schémas + middleware
```

### 🧠 Entités Métier Intégrées ✨

**CORRECTION IMPORTANTE :** Les entités sont maintenant **parfaitement intégrées** avec le système d'authentification !

#### **User - Entité Principale avec Logique Métier :**
```python
@dataclass
class User:
    """Entité User avec logique métier d'authentification"""
    id: int
    username: str
    email: str
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def can_authenticate(self) -> bool:
        """Vérifie si l'utilisateur peut s'authentifier"""
        return self.is_active and self.is_valid_email() and self.is_username_valid()
    
    def to_jwt_payload(self) -> dict:
        """Génère le payload JWT pour cet utilisateur (logique métier)"""
        return {
            "sub": str(self.id),
            "email": self.email,
            "username": self.username
        }
    
    @staticmethod
    def validate_password(password: str) -> bool:
        """Valide un mot de passe selon les règles métier"""
        return len(password) >= 6
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """Valide un nom d'utilisateur selon les règles métier"""
        return len(username) >= 3 and username.replace("_", "").isalnum()
    
    def get_display_name(self) -> str:
        """Retourne le nom d'affichage formaté"""
        return self.username.capitalize()
```

#### **UserStats - Entité avec Méthodes de Performance :**
```python
@dataclass
class UserStats:
    # ... propriétés de base
    
    def performance_rating(self) -> str:
        """Évalue la performance : Excellent/Bon/Moyen/À améliorer"""
        success_rate = self.ratio_correct_answers()
        if success_rate >= 90:
            return "Excellent"
        elif success_rate >= 70:
            return "Bon"
        elif success_rate >= 50:
            return "Moyen"
        else:
            return "À améliorer"
```

## 🔄 Use Cases Utilisant les Entités ✅

**CORRECTION :** Les use cases utilisent maintenant la **logique métier des entités** au lieu de dupliquer !

#### **AuthUseCase - Intégration Entité :**
```python
# ✅ AVANT : Duplication de logique
if len(password) < 6:
    raise ValueError("...")

# ✅ MAINTENANT : Utilise l'entité
if not User.validate_password(password):
    raise ValueError("...")

# ✅ AVANT : Création manuelle du payload
token_data = {
    "sub": str(user.id),
    "email": user.email,
    "username": user.username
}

# ✅ MAINTENANT : Utilise la logique métier
token_data = user.to_jwt_payload()

# ✅ NOUVEAU : Vérification d'éligibilité
if not user.can_authenticate():
    raise ValueError("Compte utilisateur désactivé ou invalide")
```

## 🚀 Routes Disponibles

### 🔓 **Routes Publiques (Sans authentification)**

#### **📝 Inscription**
```http
POST /users/register
```
**Corps de la requête :**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "monMotDePasseSecure123"
}
```
**Réponse (201) :**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "is_active": true,
    "created_at": "2025-06-30T08:23:47.958153"
  }
}
```

#### **🔑 Connexion**
```http
POST /users/login
```
**Corps de la requête :**
```json
{
  "email": "john@example.com",
  "password": "monMotDePasseSecure123"
}
```
**Réponse (200) :** *Identique à l'inscription*

### 🔒 **Routes Protégées (Token JWT requis)**

#### **👤 Profil Utilisateur**
```http
GET /users/profile
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
**Réponse (200) :**
```json
{
  "message": "Profil utilisateur récupéré avec succès",
  "user": {
    "user_id": 3,
    "email": "user@example.com",
    "username": "username"
  }
}
```

#### **🧪 Test d'Authentification**
```http
GET /users/protected-test
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
**Réponse (200) :**
```json
{
  "message": "Bonjour Username, vous êtes authentifié !",
  "user_id": 3,
  "token_valid": true
}
```

## 🛡️ Sécurité Renforcée

- ✅ **Tokens JWT** avec expiration (30 minutes)
- ✅ **Hachage passlib + bcrypt** des mots de passe
- ✅ **Middleware automatique** de protection des routes
- ✅ **Bearer Token Authentication**
- ✅ **Validation métier intégrée** dans les entités
- ✅ **Vérification d'éligibilité** avant authentification
- ✅ **Unicité** email et username
- ✅ **Gestion d'erreurs** robuste
- ✅ **Pas de mot de passe** dans les réponses

## 🔧 Middleware d'Authentification

### **Protection Automatique :**
```python
@app.get("/users/profile")
async def get_profile(current_user: UserFromToken = Depends(get_current_user)):
    # Route automatiquement protégée
    return {"user": current_user}
```

### **Authentification Optionnelle :**
```python
@app.get("/quiz")
async def get_quiz(current_user: Optional[UserFromToken] = Depends(get_current_user_optional)):
    # Route accessible avec ou sans token
    pass
```

## 📋 Validations & Erreurs Métier

### **Validations via Entités :**
- **Username** : `User.validate_username()` → minimum 3 caractères, alphanumérique
- **Email** : `user.is_valid_email()` → format valide
- **Password** : `User.validate_password()` → minimum 6 caractères
- **Authentification** : `user.can_authenticate()` → compte actif et valide

### **Gestion d'Erreurs :**
- `400` : Données invalides / utilisateur existe déjà
- `401` : Token invalide/expiré ou mauvais identifiants
- `403` : Compte désactivé ou accès interdit
- `500` : Erreur serveur

## 🧪 Tests Complets

### **Option 1 : Interface FastAPI Swagger (Recommandé)**
1. **Ouvre** http://localhost:8000/docs
2. **Inscris-toi** avec `POST /users/register`
3. **Copie le token** de la réponse
4. **Clique sur 🔒 "Authorize"** 
5. **Tape :** `Bearer ton_access_token_ici`
6. **Teste les routes protégées**

### **Option 2 : curl avec JWT**
```bash
# 1. Inscription et récupération du token
curl -X POST "http://localhost:8000/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "motdepasse123"
  }'

# 2. Utilisation du token pour route protégée
curl -X GET "http://localhost:8000/users/profile" \
  -H "Authorization: Bearer TON_TOKEN_ICI"
```

## 📦 Dépendances Complètes

```txt
email-validator       # Validation des emails
bcrypt               # Hachage legacy
passlib[bcrypt]      # Hachage moderne des mots de passe
python-jose[cryptography]  # Génération/validation JWT
python-multipart     # Support formulaires
```

## 🗂️ Structure Technique Corrigée

```
src/
├── domain/
│   └── entities/
│       └── user.py              # 🧠 Entités User avec logique métier intégrée ✅
├── presentation/
│   ├── controllers/
│   │   └── auth_controller.py   # 🎮 Contrôleur JWT
│   ├── middleware/
│   │   └── auth_middleware.py   # 🛡️ Protection routes
│   └── schemas/
│       └── request_models.py    # 📝 Schémas JWT
├── application/
│   ├── interfaces/
│   │   └── user_repository_interface.py  # 🔌 Interface
│   └── usecases/
│       └── auth_usecase.py      # 🧠 Utilise les entités (pas de duplication) ✅
├── infrastructure/
│   ├── auth/
│   │   └── jwt_service.py       # 🔐 Service JWT
│   └── repositories/
│       └── database/
│           └── user_repository.py # 💾 Persistance
└── main.py                      # 🚀 API avec sécurité
```

## 🎯 Fonctionnalités Complètes

### ✅ **Système d'Authentification Intégré**
- [x] Inscription avec token JWT
- [x] Connexion avec token JWT
- [x] Middleware de protection automatique
- [x] Routes protégées et publiques
- [x] **Validation métier dans les entités** ✨
- [x] **Use cases utilisant la logique des entités** ✨
- [x] **Architecture Clean parfaitement respectée** ✨
- [x] Hachage sécurisé (passlib + bcrypt)
- [x] Gestion d'erreurs robuste
- [x] Documentation API automatique

### ✅ **Entités Métier Intégrées** ✨
- [x] User avec logique d'authentification complète
- [x] Validation métier centralisée dans les entités
- [x] Génération JWT payload via l'entité
- [x] Vérification d'éligibilité métier
- [x] UserStats avec méthodes de performance
- [x] **Pas de duplication de logique** ✅

### 🔮 **Améliorations Futures**
- [ ] Refresh tokens pour sessions longues
- [ ] Rate limiting anti-spam
- [ ] Récupération de mot de passe oublié
- [ ] Système de rôles/permissions
- [ ] Logs d'authentification
- [ ] Tests automatisés

## 🏃‍♂️ Démarrage Rapide

1. **Lance l'API :**
   ```bash
   docker compose up --build -d
   ```

2. **Teste le flow complet :**
   - Va sur http://localhost:8000/docs
   - Inscris-toi → récupère le token
   - Authentifie-toi → teste les routes protégées

## 💡 Configuration JWT

Variables d'environnement (.env) :
```bash
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_EXPIRE_MINUTES=30
DB_URL=postgresql://user:pass@localhost/db
```

## 🔐 Sécurité en Production

⚠️ **Important pour la production :**
- Changer `JWT_SECRET_KEY` 
- Utiliser HTTPS uniquement
- Configurer CORS approprié
- Ajouter rate limiting
- Logs de sécurité

## 🏆 Architecture Clean Respectée

### **✅ Principe de Séparation des Responsabilités :**
- **Domain** → Logique métier pure (validations, calculs)
- **Application** → Orchestration en utilisant le domain
- **Infrastructure** → Technologies (JWT, BDD, crypto)
- **Presentation** → Interface HTTP

### **✅ Principe de Dépendance :**
- **Use Cases** → Utilisent les entités du domain
- **Contrôleurs** → Utilisent les use cases
- **Pas de duplication** → Logique centralisée dans les entités

---

*🎉 Système d'authentification JWT complet et sécurisé !*  
*Architecture Clean parfaitement respectée - Entités métier intégrées ! 🚀* 