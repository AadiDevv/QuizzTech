# 🎯 TUTORIEL : Afficher les vraies données utilisateur dans le profil

> **Mission :** Remplacer les données hardcodées par les vraies informations de l'utilisateur connecté

---

## 📋 **CE QU'ON VA FAIRE**

**AVANT :** 
- Nom : `"ABAKAR Oumar Abdallah"` (fixe)
- Email : `"oumar-abdallah.abakar@epitech.eu"` (fixe)
- Avatar : `"A"` (fixe)

**APRÈS :**
- Nom : données de l'utilisateur connecté
- Email : données de l'utilisateur connecté  
- Avatar : première lettre du username

---

## 🛠️ **ÉTAPES À SUIVRE**

### **ÉTAPE 1 : Comprendre la situation actuelle** ⏱️ *3 min*

**Pourquoi cette étape est importante :** Avant de modifier du code, il faut comprendre le problème existant. Les données hardcodées sont écrites "en dur" dans le code, ce qui signifie qu'elles ne changent jamais, peu importe qui est connecté.

**Ce que tu vas faire :** Tu vas identifier tous les endroits où les données utilisateur sont écrites de manière fixe. C'est crucial car si tu en oublies une, l'interface sera incohérente (certaines données dynamiques, d'autres fixes).

**Piège potentiel :** Ne confonds pas les données hardcodées avec les labels (comme "Pseudo:" qui doit rester fixe). On ne change que les valeurs, pas les étiquettes.

1. **Ouvre le fichier** `frontend/src/screens/ProfilScreen.tsx`

2. **Trouve les lignes hardcodées** (cherche ces lignes) :
   ```tsx
   // Ligne ~45 : Avatar fixe
   <Text style={styles.avatarLetter}>A</Text>
   
   // Ligne ~49 : Nom fixe
   <Text style={styles.userName}>ABAKAR Oumar Abdallah</Text>
   
   // Ligne ~125 : Pseudo fixe
   <Text style={styles.infoValue}>Oumar</Text>
   
   // Ligne ~130 : Email fixe
   <Text style={styles.infoValue}>oumar-abdallah.abakar@epitech.eu</Text>
   ```

3. **Question :** Tu vois le problème ? Ces données ne changent jamais ! 🤔

---

### **ÉTAPE 2 : Récupérer les données utilisateur** ⏱️ *5 min*

**Pourquoi cette étape est importante :** React utilise un système appelé "Context" pour partager des données entre composants. L'AuthContext contient déjà les informations de l'utilisateur connecté, mais ton composant ProfilScreen n'y accède pas encore.

**Ce que tu vas faire :** Tu vas "brancher" ton composant au système d'authentification existant. C'est comme connecter un appareil à une prise électrique - l'électricité (les données) existe déjà, il faut juste établir la connexion.

**Pièges potentiels :** L'ordre des imports compte en JavaScript. Si tu mets l'import d'AuthContext avant les imports React, ça peut causer des erreurs. De plus, assure-toi que le chemin `../context/AuthContext` est correct depuis le dossier `screens/`.

1. **Ajoute les imports** en haut du fichier (ligne ~2) :
   ```tsx
   // REMPLACE cette ligne :
   import React, { useState } from 'react';
   
   // PAR celle-ci :
   import React, { useState, useContext } from 'react';
   ```

2. **Ajoute l'import du contexte** (ligne ~15, après les autres imports) :
   ```tsx
   import { AuthContext } from '../context/AuthContext';
   ```

3. **Récupère les données utilisateur** dans le composant (ligne ~18, après `useState`) :
   ```tsx
   function ProfilScreen() {
     const [showStats, setShowStats] = useState(false);
     
     // 👇 AJOUTE CETTE LIGNE
     const { user } = useContext(AuthContext);
   ```

4. **Vérifie que ça marche** : ajoute temporairement cette ligne pour déboguer :
   ```tsx
   console.log('👤 Données utilisateur:', user);
   ```

---

### **ÉTAPE 3 : Remplacer les données hardcodées** ⏱️ *10 min*

**Pourquoi cette étape est importante :** C'est le cœur de la mission. Tu vas remplacer chaque donnée fixe par une donnée dynamique qui vient de l'utilisateur connecté. Cette étape transforme un profil générique en profil personnalisé.

**Ce que tu vas faire :** Tu vas utiliser la syntaxe JSX `{variable}` pour injecter des données JavaScript dans du HTML. Le `?.` (optional chaining) est crucial car les données peuvent être nulles pendant le chargement ou si l'utilisateur n'est pas connecté.

**Pièges potentiels :** Attention aux `?.` - si tu les oublies, l'app va crasher avec "Cannot read property of null". Le `|| 'valeur par défaut'` assure qu'il y a toujours quelque chose à afficher, même si les données sont vides.

#### **3.1 - Avatar dynamique**
```tsx
// REMPLACE (ligne ~45) :
<Text style={styles.avatarLetter}>A</Text>

// PAR :
<Text style={styles.avatarLetter}>
  {user?.username?.charAt(0).toUpperCase() || 'U'}
</Text>
```

**💡 Explication détaillée :** 
- `user?.username?.charAt(0)` = première lettre du nom (avec protection contre null)
- `.toUpperCase()` = convertit en majuscule pour un rendu uniforme
- `|| 'U'` = affiche "U" (pour "User") si aucune donnée n'est disponible

#### **3.2 - Nom utilisateur**
```tsx
// REMPLACE (ligne ~49) :
<Text style={styles.userName}>ABAKAR Oumar Abdallah</Text>

// PAR :
<Text style={styles.userName}>
  {user?.username || 'Utilisateur'}
</Text>
```

**💡 Pourquoi "Utilisateur" :** C'est plus professionnel que d'afficher "undefined" ou rien du tout. L'utilisateur comprend que ses données se chargent.

#### **3.3 - Pseudo dans les infos**
```tsx
// REMPLACE (ligne ~125) :
<Text style={styles.infoValue}>Oumar</Text>

// PAR :
<Text style={styles.infoValue}>
  {user?.username || 'Non défini'}
</Text>
```

**💡 Attention :** C'est la même donnée que 3.2 mais dans une section différente. C'est normal d'avoir le même username affiché à deux endroits.

#### **3.4 - Email dans les infos**
```tsx
// REMPLACE (ligne ~130) :
<Text style={styles.infoValue}>oumar-abdallah.abakar@epitech.eu</Text>

// PAR :
<Text style={styles.infoValue}>
  {user?.email || 'Non défini'}
</Text>
```

**💡 Sécurité :** L'email vient du backend via l'authentification, donc il est déjà validé. Pas besoin de vérifications supplémentaires.

---

### **ÉTAPE 4 : Tester ton travail** ⏱️ *5 min*

**Pourquoi cette étape est importante :** Le test est crucial en développement. Tu peux avoir écrit du code parfait, mais s'il y a une petite erreur de frappe ou de syntaxe, rien ne fonctionnera. Le test te permet de valider que ta logique est correcte.

**Ce que tu vas faire :** Tu vas vérifier que ton code fonctionne dans tous les cas : utilisateur connecté, utilisateur déconnecté, et pendant le chargement. C'est important de tester ces différents états.

**Pièges potentiels :** Si l'app ne démarre pas, regarde la console pour les erreurs de syntaxe. Si les données n'apparaissent pas, vérifie que tu es bien connecté et que le console.log affiche les bonnes données.

1. **Sauvegarde** le fichier (`Ctrl+S`)

2. **Lance l'app** :
   ```bash
   cd frontend
   npm start
   ```

3. **Connecte-toi** avec un compte

4. **Va sur l'onglet Profil** et vérifie :
   - ✅ L'avatar affiche la première lettre de ton username
   - ✅ Le nom affiche ton username
   - ✅ L'email affiche ton email
   - ✅ Pas d'erreurs dans la console

5. **Supprime la ligne de debug** :
   ```tsx
   // SUPPRIME cette ligne :
   console.log('👤 Données utilisateur:', user);
   ```

---

## 🔧 **DÉPANNAGE**

### **Problème : L'app crash**
```
❌ Error: Cannot read property 'username' of null
```
**Solution :** Tu as oublié le `?.` (optional chaining)
```tsx
// ❌ MAUVAIS :
{user.username}

// ✅ CORRECT :
{user?.username}
```

### **Problème : Données vides**
```
Affiche : "Utilisateur" au lieu du vrai nom
```
**Solutions possibles :**
1. L'utilisateur n'est pas connecté
2. Vérifier la console : `console.log('👤 User:', user)`
3. Vérifier que AuthContext fonctionne

### **Problème : Import non trouvé**
```
❌ Module not found: Can't resolve '../context/AuthContext'
```
**Solution :** Vérifier le chemin du fichier depuis `screens/`

---

## 📚 **CE QUE TU AS APPRIS**

1. **useContext** : Comment récupérer des données partagées
2. **Optional chaining (`?.`)** : Éviter les erreurs si les données sont nulles
3. **Logique conditionnelle** : Afficher des valeurs par défaut
4. **Debugging** : Utiliser `console.log` pour vérifier les données

---

## 🎯 **PROCHAINES ÉTAPES (bonus)**

Si tu veux aller plus loin :

1. **Ajouter une photo de profil** au lieu de juste une lettre
2. **Récupérer plus de données** depuis l'API (date de création, etc.)
3. **Ajouter un loading** pendant le chargement des données
4. **Permettre la modification** du profil

---



🎉 **Bravo ! Tu as rendu le profil dynamique !** 