# 🎮 SIMULATEUR ELO - TESTS DOMAINE

Ce script utilise directement les **entités de votre domaine** (Clean Architecture) pour simuler et analyser le système Elo de manière réaliste.

## 🚀 Utilisation Rapide

```bash
# 1. Installation des dépendances (optionnel, pour graphiques)
./install_deps.sh

# 2. Lancer la simulation
cd tests
python3 domain_elo_simulation.py
```

## 🎛️ Centre de Contrôle

Toutes les configurations sont dans les **variables globales** en haut du script :

### 📊 SIMULATION_CONFIG
```python
SIMULATION_CONFIG = {
    "users_per_profile": 3,          # Utilisateurs par profil/combinaison
    "attempts_per_user": 40,         # Tentatives par utilisateur
    "questions_per_quiz": 15,        # Questions par quiz
    "save_detailed_results": True,   # Sauvegarder JSON
    "generate_graphs": True,         # Graphiques (nécessite matplotlib)
}
```

### 🎭 USER_PROFILES
4 profils prédéfinis : **expert**, **competent**, **novice**, **debutant**

Chaque profil a :
- `base_success_rate` : Taux de réussite de base
- `variance` : Variabilité de performance
- `speed_factor` : Facteur de vitesse
- `learning_curve` : Progression d'apprentissage

### ⚡ DIFFICULTY_CONFIG
```python
DIFFICULTY_CONFIG = {
    "facile": {"xp_factor": 1.0},
    "moyen": {"xp_factor": 1.3},     # 👈 Vos valeurs recommandées
    "difficile": {"xp_factor": 1.6}  # 👈 Vos valeurs recommandées
}
```

## 📊 Résultats Générés

### 📁 Fichiers de Sortie
- `complete_simulation_results.json` : Données complètes avec historique
- `simulation_summary.csv` : Résumé tabulaire
- `*.png` : Graphiques (si matplotlib installé)

### 📈 Analyses Automatiques
1. **Statistiques globales** : Moyennes, écarts, ranges
2. **Analyse par profil** : Performance de chaque type d'utilisateur
3. **Analyse par difficulté** : Équilibre des niveaux
4. **Corrélation performance/Elo** : Validation système
5. **Convergence** : Stabilité à long terme
6. **Santé du système** : Score global avec recommandations

## 🔧 Personnalisation

### Modifier les Profils d'Utilisateurs
```python
USER_PROFILES["mon_profil"] = {
    "base_success_rate": 0.60,
    "variance": 0.12,
    "speed_factor": 1.1,
    "learning_curve": 0.025,
    "description": "Mon profil personnalisé"
}
```

### Ajuster la Simulation
```python
SIMULATION_CONFIG = {
    "users_per_profile": 5,      # Plus d'utilisateurs
    "attempts_per_user": 100,    # Plus de tentatives
    "questions_per_quiz": 20,    # Quiz plus longs
}
```

### Modifier les Seuils d'Analyse
```python
ANALYSIS_CONFIG = {
    "correlation_threshold": 0.8,    # Seuil de corrélation plus strict
    "elo_range_min": 150,           # Range acceptable plus petit
    "elo_range_max": 500,           
}
```

## 🎯 Interprétation des Résultats

### ✅ Système Sain
- **Corrélation** performance/Elo > 0.7
- **Range Elo** entre 200-600 points
- **Différenciation** claire entre profils
- **Stabilité** > 40% d'utilisateurs stables

### ⚠️ Problèmes Possibles
- **Corrélation faible** : Revoir calcul Elo ou difficultés
- **Range trop large** : Réduire facteur K
- **Pas de différenciation** : Ajuster profils ou système
- **Instabilité** : Augmenter nombre de tentatives

### 🏆 Score de Santé
- **80-100** : Excellent système
- **60-79** : Bon équilibre
- **40-59** : Améliorations nécessaires
- **<40** : Problèmes majeurs

## 🔬 Utilisation Avancée

### Tester Différentes Configurations
1. Modifier `DIFFICULTY_CONFIG` pour tester de nouveaux facteurs XP
2. Ajuster `USER_PROFILES` pour simuler différents types d'utilisateurs
3. Changer `SIMULATION_CONFIG` pour des tests plus poussés

### Analyser des Scénarios Spécifiques
- **Test A/B** : Comparer anciennes vs nouvelles valeurs
- **Stress test** : Augmenter le nombre d'utilisateurs/tentatives
- **Edge cases** : Tester des profils extrêmes

### Validation Continue
- Lancer après chaque modification du système Elo
- Comparer les rapports avant/après changements
- Utiliser les CSV pour analyses externes (Excel, R, etc.)

## 🏗️ Architecture

Le script utilise directement :
- ✅ `User`, `UserStats`, `UserQuizAttempt` (vos entités)
- ✅ `Category`, `Difficulty`, `Level` (vos types)
- ✅ Toute la logique métier de `add_quiz_attempt()`
- ✅ Calcul automatique XP avec `calculate_xp_earned()`

**Avantage** : Tests 100% réalistes avec votre vraie logique !

## 🐛 Dépannage

### Erreur d'Import
```
❌ Erreur d'import des entités du domaine
```
➡️ Vérifier que le script est dans `/tests/` et que `/backend/src/` existe

### Pas de Graphiques
```
⚠️ matplotlib non disponible - graphiques désactivés
```
➡️ Installer : `pip3 install matplotlib --user`

### Performances Lentes
➡️ Réduire `users_per_profile` ou `attempts_per_user` dans `SIMULATION_CONFIG`

---

🎯 **Ce script vous donne un contrôle total sur les tests de votre système Elo !**