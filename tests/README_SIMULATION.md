# 🎮 SIMULATEUR ELO - TESTS SYSTÈME

## 🚀 Utilisation

**Point d'entrée unique** : Utiliser `quick_test.py` pour tout

```bash
cd tests
python3 quick_test.py
```

## 🎯 Deux Types de Tests

### 1. **Test Domaine** (`domain_elo_simulation.py`)
- ✅ Utilise vos **vraies entités** du domaine
- ✅ Logique métier **100% réaliste**
- ✅ Tests avec la vraie implémentation
- 🎛️ Configurations simples à modifier

### 2. **Test Avancé** (`advanced_elo_simulator.py`) 
- 📊 **Analyse statistique** poussée
- 📈 **Métriques business** détaillées  
- 🔬 **Validation mathématique** rigoureuse
- 📄 **Rapports complets** avec recommandations

## 📊 Résultats

Les deux tests génèrent :
- 📁 Dossier `simulation_results/`
- 📋 Fichier CSV résumé
- 📄 Analyse JSON complète
- 📈 Graphiques (si matplotlib installé)

## 🔧 Configuration

Toutes les configurations sont dans les variables en haut de chaque script :
- **Profils utilisateurs** : expert, competent, novice, débutant
- **Difficultés** : facile (0.8), moyen (1.0), difficile (1.3) 
- **Paramètres** : nombre d'utilisateurs, tentatives, questions

## 🧹 Nettoyage

```bash
# Nettoyer tous les résultats
./clean_results.sh

# Ou via le simulateur avancé
python3 advanced_elo_simulator.py clean
```

---

🎯 **Un script = une approche. Utilisez quick_test.py pour choisir !**