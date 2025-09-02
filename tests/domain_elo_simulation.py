15#!/usr/bin/env python3
"""
SCRIPT DE TEST INTÉGRÉ - SIMULATION ELO AVEC ARCHITECTURE CLEAN

Ce script utilise directement les entités du domaine pour simuler et analyser
le système Elo de manière réaliste et complète.

Auteur: Test automatisé pour validation système
"""

# =============================================================================
# CENTRE DE CONTRÔLE - PARAMÈTRES GLOBAUX DE SIMULATION
# =============================================================================

# 📊 PARAMÈTRES DE SIMULATION
SIMULATION_CONFIG = {
    "users_per_profile": 3,
    "attempts_per_user": 150,
    "questions_per_quiz": 15,        # Questions par quiz (standard)
    "save_detailed_results": True,   # Sauvegarder les résultats JSON
    "generate_graphs": False,        # Désactiver graphiques pour test rapide
    "output_dir": "simulation_results"  # Dossier de sortie
}

# 🎭 PROFILS D'UTILISATEURS (performance patterns)
USER_PROFILES = {
    "expert": {
        "base_success_rate": 0.90,   # Vraiment expert
        "variance": 0.08,            # Très stable
        "speed_factor": 0.7,         # Très rapide
        "learning_curve": 0.002,     # Progression minimale (déjà expert)
        "description": "Expert avec performance élevée et très stable"
    },
    "competent": {
        "base_success_rate": 0.75,   # Écart plus net avec expert
        "variance": 0.12,
        "speed_factor": 0.9,
        "learning_curve": 0.005,      # Progression modérée
        "description": "Utilisateur compétent avec progression modérée"
    },
    "novice": {
        "base_success_rate": 0.55,   # Plus réaliste
        "variance": 0.18,
        "speed_factor": 1.2,
        "learning_curve": 0.006,     # Apprentissage visible mais réaliste
        "description": "Débutant avec apprentissage progressif"
    },
    "debutant": {
        "base_success_rate": 0.30,   # Vraiment débutant
        "variance": 0.20,            # Très variable
        "speed_factor": 1.5,
        "learning_curve": 0.003,     # Progression lente mais réelle
        "description": "Novice avec beaucoup de variabilité"
    }
}

# ⚡ CONFIGURATION DES DIFFICULTÉS
DIFFICULTY_CONFIG = {
    "facile": {"id": 1, "name": "Facile", "xp_factor": 0.8},
    "moyen": {"id": 2, "name": "Moyen", "xp_factor": 1.3},
    "difficile": {"id": 3, "name": "Difficile", "xp_factor": 1.6}
}

# 🏷️ CONFIGURATION DES CATÉGORIES  
CATEGORY_CONFIG = {
    "python": {"id": 1, "name": "Python", "source": "python"},
    "javascript": {"id": 2, "name": "JavaScript", "source": "javascript"},
    "docker": {"id": 3, "name": "Docker", "source": "docker"}
}

# 📈 PARAMÈTRES D'ANALYSE
ANALYSIS_CONFIG = {
    "correlation_threshold": 0.7,    # Seuil pour corrélation acceptable
    "min_profile_gap": 50,          # Écart minimum entre profils adjacents
    "elo_range_min": 150,           # Range Elo minimum (3 gaps × 50 = 150)
    "elo_range_max": 400,           # Range Elo maximum (plus réaliste que 600)
    "convergence_threshold": 8,     # Seuil de stabilité (plus strict: 8 au lieu de 15)
    "max_volatility": 12,           # Volatilité maximum acceptable sur 10 dernières tentatives
    "generate_individual_charts": False,  # Graphiques individuels par utilisateur
}

# =============================================================================
# IMPORTS ET SETUP
# =============================================================================

import sys
import os
import json
import random
import statistics
import math
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import asdict
from collections import defaultdict

# Ajouter le backend au path pour importer les entités du domaine
backend_path = Path(__file__).parent.parent / "backend" / "src"
sys.path.insert(0, str(backend_path))

try:
    from domain.entities.user import User, UserStats, UserQuizAttempt
    from domain.entities.types import Category, Difficulty, Level
except ImportError as e:
    print(f"❌ Erreur d'import des entités du domaine: {e}")
    print("Vérifiez que le script est dans le bon répertoire et que les entités existent.")
    sys.exit(1)

# Imports optionnels pour les graphiques
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    if SIMULATION_CONFIG["generate_graphs"]:
        print("⚠️  matplotlib non disponible - graphiques désactivés")
        SIMULATION_CONFIG["generate_graphs"] = False

# =============================================================================
# CLASSE PRINCIPALE DE SIMULATION
# =============================================================================

class DomainEloSimulation:
    """Simulateur ELO utilisant les vraies entités du domaine"""
    
    def __init__(self):
        self.categories = self._create_categories()
        self.difficulties = self._create_difficulties()
        self.level = self._create_default_level()
        self.simulation_results = []
        self.detailed_attempts = []
        
        # Créer le dossier de sortie
        self.output_dir = Path(SIMULATION_CONFIG["output_dir"])
        self.output_dir.mkdir(exist_ok=True)
        
        print("🚀 Initialisation du simulateur avec les entités du domaine")
        print(f"📁 Résultats seront sauvés dans: {self.output_dir}")

    def _create_categories(self) -> List[Category]:
        """Crée les catégories de test"""
        return [
            Category(
                id=config["id"],
                name=config["name"], 
                source=config["source"],
                isTag=False,
                external_id=None
            )
            for config in CATEGORY_CONFIG.values()
        ]

    def _create_difficulties(self) -> List[Difficulty]:
        """Crée les difficultés de test"""
        return [
            Difficulty(
                id=config["id"],
                name=config["name"],
                xp_factor=config["xp_factor"]
            )
            for config in DIFFICULTY_CONFIG.values()
        ]

    def _create_default_level(self) -> Level:
        """Crée un niveau par défaut"""
        return Level(id=1, name="Débutant", min_xp=0, max_xp=1000)

    def _create_user_stats(self, user_id: int, username: str, profile_type: str,
                          category: Category, difficulty: Difficulty) -> UserStats:
        """Crée des UserStats initiales pour un utilisateur"""
        user = User(
            id=user_id,
            username=username,
            email=f"{username}@simulation.test",
            is_active=True,
            created_at=datetime.now()
        )
        
        return UserStats(
            id=None,
            user=user,
            category=category,
            difficulty=difficulty,
            total_quizzes=0,
            total_questions=0,
            total_correct_answers=0,
            total_xp=0.0,
            level=self.level,
            total_time_spent=0,
            elo_rating=1500.0  # Rating Elo initial standard
        )

    def _generate_quiz_attempt(self, user_stats: UserStats, profile: Dict, 
                             attempt_id: int, attempt_number: int) -> UserQuizAttempt:
        """Génère une tentative de quiz réaliste basée sur le profil"""
        
        # Paramètres de base
        total_questions = SIMULATION_CONFIG["questions_per_quiz"]
        base_success = profile["base_success_rate"]
        variance = profile["variance"]
        
        # Effet d'apprentissage progressif (courbe logarithmique réaliste)
        # Utilisation de log(1 + x) pour éviter la croissance infinie
        learning_boost = profile["learning_curve"] * math.log(1 + attempt_number)
        
        # Limite d'amélioration basée sur le niveau de base (plus réaliste)
        # Un expert ne peut que légèrement s'améliorer, un débutant a plus de marge
        max_improvement = (1.0 - base_success) * 0.3  # Max 30% d'amélioration relative
        capped_boost = min(learning_boost, max_improvement)
        
        adjusted_success = min(0.98, base_success + capped_boost)  # Plafond absolu à 98%
        
        # Ajustement selon la difficulté (plus réaliste)
        difficulty_penalty = (user_stats.difficulty.xp_factor - 1.0) * 0.20
        final_success_rate = max(0.05, adjusted_success - difficulty_penalty)
        
        # Ajouter variance réaliste
        actual_rate = random.gauss(final_success_rate, variance)
        actual_rate = max(0.0, min(1.0, actual_rate))
        
        # Calculer les bonnes réponses
        correct_answers = max(0, min(total_questions, 
                                   int(random.gauss(actual_rate * total_questions, 0.8))))
        
        # Temps réaliste basé sur la performance et le profil
        base_time_per_question = 20  # secondes
        speed_factor = profile["speed_factor"]
        
        # Les meilleurs vont plus vite, les moins bons plus lentement
        performance_speed_factor = 1.2 - (actual_rate * 0.4)
        time_variance = random.gauss(1.0, 0.15)
        
        time_taken = (total_questions * base_time_per_question * 
                     speed_factor * performance_speed_factor * time_variance)
        time_taken = max(30, time_taken)  # Minimum 30 secondes
        
        return UserQuizAttempt(
            id=attempt_id,
            user=user_stats.user,
            category=user_stats.category,
            difficulty=user_stats.difficulty,
            correct_answers=correct_answers,
            time_taken_seconds=time_taken,
            attempted_at=datetime.now() - timedelta(
                minutes=random.randint(0, 10080)  # Dans la dernière semaine
            )
            # xp_earned sera calculé automatiquement dans le constructeur
        )

    def run_simulation(self) -> None:
        """Lance la simulation complète"""
        print("\n🎮 DÉMARRAGE DE LA SIMULATION ELO")
        print("=" * 70)
        
        config = SIMULATION_CONFIG
        print(f"📊 Configuration:")
        print(f"   • {config['users_per_profile']} utilisateurs par profil/combinaison")
        print(f"   • {config['attempts_per_user']} tentatives par utilisateur")
        print(f"   • {len(USER_PROFILES)} profils × {len(self.categories)} catégories × {len(self.difficulties)} difficultés")
        print(f"   • Total estimé: {len(USER_PROFILES) * len(self.categories) * len(self.difficulties) * config['users_per_profile']} utilisateurs")
        
        user_id = 1
        attempt_id = 1
        
        total_combinations = (len(USER_PROFILES) * len(self.categories) * 
                            len(self.difficulties) * config['users_per_profile'])
        current_combination = 0
        
        # Pour chaque profil
        for profile_name, profile_data in USER_PROFILES.items():
            print(f"\n🎭 Simulation profil '{profile_name.upper()}':")
            print(f"   {profile_data['description']}")
            
            # Pour chaque combinaison catégorie/difficulté
            for category in self.categories:
                for difficulty in self.difficulties:
                    
                    # Créer plusieurs utilisateurs par profil
                    for user_num in range(config['users_per_profile']):
                        current_combination += 1
                        username = f"{profile_name}_{category.name}_{difficulty.name}_{user_num+1}"
                        
                        # Créer les stats initiales
                        user_stats = self._create_user_stats(
                            user_id, username, profile_name, category, difficulty
                        )
                        
                        # Historique pour analyse
                        elo_history = [user_stats.elo_rating]
                        attempt_details = []
                        
                        # Simuler les tentatives
                        for attempt_num in range(config['attempts_per_user']):
                            attempt = self._generate_quiz_attempt(
                                user_stats, profile_data, attempt_id, attempt_num
                            )
                            
                            # Les XP sont déjà calculés automatiquement dans le constructeur
                            auto_xp = attempt.xp_earned
                            
                            # Mettre à jour les stats avec la vraie logique du domaine
                            user_stats = user_stats.add_quiz_attempt(attempt, config['questions_per_quiz'])
                            
                            # Enregistrer l'historique
                            elo_history.append(user_stats.elo_rating)
                            attempt_details.append({
                                "attempt_num": attempt_num + 1,
                                "correct": attempt.correct_answers,
                                "time": attempt.time_taken_seconds,
                                "auto_xp": auto_xp,
                                "elo_after": user_stats.elo_rating,
                                "performance": (attempt.correct_answers / config['questions_per_quiz']) * 100
                            })
                            
                            attempt_id += 1
                        
                        # Stocker les résultats
                        result = {
                            "user_id": user_id,
                            "username": username,
                            "profile": profile_name,
                            "category": category.name,
                            "difficulty": difficulty.name,
                            "difficulty_factor": difficulty.xp_factor,
                            "initial_elo": 1500.0,
                            "final_elo": user_stats.elo_rating,
                            "elo_change": user_stats.elo_rating - 1500.0,
                            "total_quizzes": user_stats.total_quizzes,
                            "total_questions": user_stats.total_questions,
                            "total_correct": user_stats.total_correct_answers,
                            "success_rate": user_stats.ratio_correct_answers(),
                            "total_xp": user_stats.total_xp,
                            "elo_history": elo_history,
                            "attempt_details": attempt_details
                        }
                        
                        self.simulation_results.append(result)
                        user_id += 1
                        
                        # Affichage du progrès
                        if current_combination % 10 == 0:
                            progress = (current_combination / total_combinations) * 100
                            print(f"   📈 Progrès: {current_combination}/{total_combinations} ({progress:.1f}%)")
        
        print(f"\n🎉 Simulation terminée !")
        print(f"✅ {len(self.simulation_results)} utilisateurs simulés")
        print(f"🎯 {sum(len(r['attempt_details']) for r in self.simulation_results)} tentatives générées")

    def analyze_results(self) -> Dict:
        """Analyse complète des résultats"""
        if not self.simulation_results:
            print("❌ Aucune donnée à analyser")
            return {}
        
        print(f"\n🔬 ANALYSE DES RÉSULTATS")
        print("=" * 50)
        
        analysis = {
            "global_stats": self._analyze_global_stats(),
            "profile_analysis": self._analyze_by_profile(),
            "difficulty_analysis": self._analyze_by_difficulty(),
            "correlation_analysis": self._analyze_correlation(),
            "convergence_analysis": self._analyze_convergence(),
            "system_health": self._analyze_system_health()
        }
        
        return analysis

    def _analyze_global_stats(self) -> Dict:
        """Statistiques globales"""
        results = self.simulation_results
        
        stats = {
            "total_users": len(results),
            "avg_final_elo": statistics.mean([r["final_elo"] for r in results]),
            "median_final_elo": statistics.median([r["final_elo"] for r in results]),
            "elo_std": statistics.stdev([r["final_elo"] for r in results]),
            "min_elo": min([r["final_elo"] for r in results]),
            "max_elo": max([r["final_elo"] for r in results]),
            "elo_range": max([r["final_elo"] for r in results]) - min([r["final_elo"] for r in results]),
            "avg_elo_change": statistics.mean([r["elo_change"] for r in results]),
            "total_attempts": sum([r["total_quizzes"] for r in results])
        }
        
        print(f"📊 STATISTIQUES GLOBALES:")
        print(f"   Utilisateurs: {stats['total_users']}")
        print(f"   Elo final moyen: {stats['avg_final_elo']:.1f} (±{stats['elo_std']:.1f})")
        print(f"   Range Elo: {stats['min_elo']:.1f} - {stats['max_elo']:.1f} (écart: {stats['elo_range']:.1f})")
        print(f"   Changement moyen: {stats['avg_elo_change']:+.1f}")
        
        return stats

    def _analyze_by_profile(self) -> Dict:
        """Analyse par profil d'utilisateur"""
        profile_stats = {}
        
        print(f"\n👥 ANALYSE PAR PROFIL:")
        print(f"{'Profil':<12} {'Nb':<4} {'Elo Final':<10} {'Δ Elo':<8} {'Réussite':<9} {'XP Total':<8}")
        print("-" * 65)
        
        for profile in USER_PROFILES.keys():
            profile_results = [r for r in self.simulation_results if r["profile"] == profile]
            if profile_results:
                stats = {
                    "count": len(profile_results),
                    "avg_elo": statistics.mean([r["final_elo"] for r in profile_results]),
                    "avg_change": statistics.mean([r["elo_change"] for r in profile_results]),
                    "avg_success": statistics.mean([r["success_rate"] for r in profile_results]),
                    "avg_xp": statistics.mean([r["total_xp"] for r in profile_results]),
                    "elo_std": statistics.stdev([r["final_elo"] for r in profile_results]) if len(profile_results) > 1 else 0
                }
                
                profile_stats[profile] = stats
                
                print(f"{profile:<12} {stats['count']:<4} {stats['avg_elo']:<10.1f} "
                      f"{stats['avg_change']:<+8.1f} {stats['avg_success']:<9.1f}% {stats['avg_xp']:<8.0f}")
        
        return profile_stats

    def _analyze_by_difficulty(self) -> Dict:
        """Analyse par difficulté"""
        difficulty_stats = {}
        
        print(f"\n⚡ ANALYSE PAR DIFFICULTÉ:")
        print(f"{'Difficulté':<12} {'Factor':<7} {'Nb':<4} {'Elo Final':<10} {'Δ Elo':<8} {'Rating Théo':<12}")
        print("-" * 70)
        
        for difficulty in self.difficulties:
            diff_results = [r for r in self.simulation_results if r["difficulty"] == difficulty.name]
            if diff_results:
                expected_rating = 1500 + (difficulty.xp_factor - 1.0) * 200
                
                stats = {
                    "count": len(diff_results),
                    "factor": difficulty.xp_factor,
                    "avg_elo": statistics.mean([r["final_elo"] for r in diff_results]),
                    "avg_change": statistics.mean([r["elo_change"] for r in diff_results]),
                    "expected_rating": expected_rating,
                    "deviation": statistics.mean([r["final_elo"] for r in diff_results]) - expected_rating
                }
                
                difficulty_stats[difficulty.name] = stats
                
                print(f"{difficulty.name:<12} {stats['factor']:<7} {stats['count']:<4} "
                      f"{stats['avg_elo']:<10.1f} {stats['avg_change']:<+8.1f} {stats['expected_rating']:<12.1f}")
        
        return difficulty_stats

    def _analyze_correlation(self) -> Dict:
        """Analyse de corrélation performance/Elo"""
        success_rates = [r["success_rate"] for r in self.simulation_results]
        final_elos = [r["final_elo"] for r in self.simulation_results]  # FIX: Utiliser final_elo
        
        # Calcul de corrélation de Pearson
        n = len(success_rates)
        if n < 2:
            return {"correlation": 0, "strength": "insufficient_data"}
        
        mean_success = statistics.mean(success_rates)
        mean_elo = statistics.mean(final_elos)  # FIX: Cohérence variable
        
        numerator = sum((success_rates[i] - mean_success) * (final_elos[i] - mean_elo) for i in range(n))
        denom_success = sum((success_rates[i] - mean_success) ** 2 for i in range(n))
        denom_elo = sum((final_elos[i] - mean_elo) ** 2 for i in range(n))  # FIX: Cohérence variable
        
        correlation = 0
        if denom_success > 0 and denom_elo > 0:
            correlation = numerator / math.sqrt(denom_success * denom_elo)
        
        # Évaluation de la force de corrélation
        if abs(correlation) >= 0.9:
            strength = "excellente"
        elif abs(correlation) >= 0.7:
            strength = "forte"
        elif abs(correlation) >= 0.5:
            strength = "modérée"
        elif abs(correlation) >= 0.3:
            strength = "faible"
        else:
            strength = "très_faible"
        
        stats = {
            "correlation": correlation,
            "strength": strength,
            "threshold_met": abs(correlation) >= ANALYSIS_CONFIG["correlation_threshold"]
        }
        
        print(f"\n🎯 CORRÉLATION PERFORMANCE ↔ ELO:")
        print(f"   Coefficient: {correlation:.3f}")
        print(f"   Force: {strength}")
        print(f"   Seuil acceptable ({ANALYSIS_CONFIG['correlation_threshold']}): {'✅' if stats['threshold_met'] else '❌'}")
        
        return stats

    def _analyze_convergence(self) -> Dict:
        """Analyse de la convergence du système"""
        convergence_stats = {
            "stable_users": 0,
            "growing_users": 0,
            "declining_users": 0,
            "avg_volatility": 0
        }
        
        volatilities = []
        
        for user in self.simulation_results:
            elo_history = user["elo_history"]
            if len(elo_history) >= 10:
                # Analyser les 10 dernières valeurs
                recent_values = elo_history[-10:]
                volatility = statistics.stdev(recent_values) if len(recent_values) > 1 else 0
                volatilities.append(volatility)
                
                # Tendance
                first_half = statistics.mean(recent_values[:5])
                second_half = statistics.mean(recent_values[5:])
                diff = second_half - first_half
                
                threshold = ANALYSIS_CONFIG["convergence_threshold"]
                if abs(diff) < threshold:
                    convergence_stats["stable_users"] += 1
                elif diff > threshold:
                    convergence_stats["growing_users"] += 1
                else:
                    convergence_stats["declining_users"] += 1
        
        if volatilities:
            convergence_stats["avg_volatility"] = statistics.mean(volatilities)
        
        total = len(self.simulation_results)
        print(f"\n📈 ANALYSE DE CONVERGENCE:")
        print(f"   Utilisateurs stables: {convergence_stats['stable_users']} ({convergence_stats['stable_users']/total*100:.1f}%)")
        print(f"   En progression: {convergence_stats['growing_users']} ({convergence_stats['growing_users']/total*100:.1f}%)")
        print(f"   En déclin: {convergence_stats['declining_users']} ({convergence_stats['declining_users']/total*100:.1f}%)")
        print(f"   Volatilité moyenne: {convergence_stats['avg_volatility']:.1f} points")
        
        return convergence_stats

    def _analyze_system_health(self) -> Dict:
        """Évaluation globale de la santé du système"""
        global_stats = self._analyze_global_stats()
        correlation = self._analyze_correlation()
        
        health = {
            "score": 0,
            "issues": [],
            "strengths": [],
            "recommendations": []
        }
        
        # Évaluation du range Elo
        elo_range = global_stats["elo_range"]
        if ANALYSIS_CONFIG["elo_range_min"] <= elo_range <= ANALYSIS_CONFIG["elo_range_max"]:
            health["strengths"].append("Range Elo équilibrée")
            health["score"] += 25
        else:
            health["issues"].append(f"Range Elo problématique: {elo_range:.0f}")
            if elo_range < ANALYSIS_CONFIG["elo_range_min"]:
                health["recommendations"].append("Augmenter le facteur K ou ajuster les difficultés")
            else:
                health["recommendations"].append("Réduire le facteur K ou réajuster les difficultés")
        
        # Évaluation de la corrélation
        if correlation["correlation"] >= 0.9:
            health["strengths"].append("Excellente corrélation performance/Elo")
            health["score"] += 30
        elif correlation["correlation"] >= 0.7:
            health["strengths"].append("Bonne corrélation performance/Elo")
            health["score"] += 20
        else:
            health["issues"].append("Corrélation performance/Elo insuffisante")
            health["recommendations"].append("Revoir la logique de calcul Elo ou les facteurs de difficulté")
        
        # Évaluation de la différenciation entre profils
        profile_analysis = self._analyze_by_profile()
        profile_gaps = []
        profiles_sorted = sorted(profile_analysis.items(), key=lambda x: x[1]["avg_elo"])
        for i in range(len(profiles_sorted) - 1):
            gap = profiles_sorted[i+1][1]["avg_elo"] - profiles_sorted[i][1]["avg_elo"]
            profile_gaps.append(gap)
        
        min_gap = ANALYSIS_CONFIG["min_profile_gap"]
        if profile_gaps and min(profile_gaps) >= min_gap:
            health["strengths"].append(f"Bonne différenciation entre profils (min: {min(profile_gaps):.0f})")
            health["score"] += 25
        else:
            actual_min = min(profile_gaps) if profile_gaps else 0
            health["issues"].append(f"Différenciation insuffisante: {actual_min:.0f} < {min_gap}")
            health["recommendations"].append(f"Augmenter facteur K pour atteindre {min_gap}+ points d'écart")
        
        # Évaluation de la stabilité
        convergence = self._analyze_convergence()
        stable_ratio = convergence["stable_users"] / len(self.simulation_results)
        if stable_ratio > 0.4:
            health["strengths"].append("Bonne stabilité du système")
            health["score"] += 20
        else:
            health["issues"].append("Système potentiellement instable")
            health["recommendations"].append("Considérer ajuster le nombre de tentatives ou le facteur K")
        
        # Évaluation globale
        if health["score"] >= 80:
            health["grade"] = "Excellent"
        elif health["score"] >= 60:
            health["grade"] = "Bon"
        elif health["score"] >= 40:
            health["grade"] = "Moyen"
        else:
            health["grade"] = "Problématique"
        
        print(f"\n🏥 SANTÉ DU SYSTÈME:")
        print(f"   Score global: {health['score']}/100 ({health['grade']})")
        
        if health["strengths"]:
            print(f"   ✅ Points forts:")
            for strength in health["strengths"]:
                print(f"      • {strength}")
        
        if health["issues"]:
            print(f"   ⚠️  Problèmes détectés:")
            for issue in health["issues"]:
                print(f"      • {issue}")
        
        if health["recommendations"]:
            print(f"   💡 Recommandations:")
            for rec in health["recommendations"]:
                print(f"      • {rec}")
        
        return health

    def generate_visualizations(self) -> None:
        """Génère des visualisations graphiques"""
        if not MATPLOTLIB_AVAILABLE or not SIMULATION_CONFIG["generate_graphs"]:
            print("\n📊 Génération de graphiques désactivée")
            return
        
        print(f"\n📊 GÉNÉRATION DES VISUALISATIONS")
        print("-" * 40)
        
        # 1. Distribution des Elo finaux
        self._plot_elo_distribution()
        
        # 2. Évolution Elo par profil
        self._plot_elo_evolution_by_profile()
        
        # 3. Corrélation performance vs Elo
        self._plot_performance_correlation()
        
        # 4. Comparaison par difficulté
        self._plot_difficulty_comparison()
        
        print(f"✅ Graphiques sauvegardés dans {self.output_dir}")

    def _plot_elo_distribution(self) -> None:
        """Graphique de distribution des Elo finaux"""
        plt.figure(figsize=(12, 8))
        
        # Données par profil
        for profile in USER_PROFILES.keys():
            profile_data = [r["final_elo"] for r in self.simulation_results if r["profile"] == profile]
            if profile_data:
                plt.hist(profile_data, alpha=0.7, label=f"{profile.title()}", bins=20)
        
        plt.xlabel("Elo Final")
        plt.ylabel("Nombre d'utilisateurs")
        plt.title("Distribution des Ratings Elo Finaux par Profil")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.output_dir / "elo_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()

    def _plot_elo_evolution_by_profile(self) -> None:
        """Graphique d'évolution Elo moyenne par profil"""
        plt.figure(figsize=(14, 8))
        
        # Calculer l'évolution moyenne par profil
        for profile in USER_PROFILES.keys():
            profile_users = [r for r in self.simulation_results if r["profile"] == profile]
            if not profile_users:
                continue
            
            # Moyenne des historiques
            max_length = max(len(u["elo_history"]) for u in profile_users)
            avg_evolution = []
            
            for step in range(max_length):
                values = []
                for user in profile_users:
                    if step < len(user["elo_history"]):
                        values.append(user["elo_history"][step])
                if values:
                    avg_evolution.append(statistics.mean(values))
            
            plt.plot(range(len(avg_evolution)), avg_evolution, 
                    label=f"{profile.title()}", linewidth=2, marker='o', markersize=3)
        
        plt.xlabel("Numéro de tentative")
        plt.ylabel("Rating Elo moyen")
        plt.title("Évolution du Rating Elo par Profil d'Utilisateur")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.output_dir / "elo_evolution.png", dpi=300, bbox_inches='tight')
        plt.close()

    def _plot_performance_correlation(self) -> None:
        """Graphique de corrélation performance vs changement Elo"""
        plt.figure(figsize=(12, 8))
        
        # Données par profil avec couleurs différentes
        colors = ['red', 'blue', 'green', 'orange']
        for i, profile in enumerate(USER_PROFILES.keys()):
            profile_data = [r for r in self.simulation_results if r["profile"] == profile]
            if profile_data:
                x = [r["success_rate"] for r in profile_data]
                y = [r["elo_change"] for r in profile_data]
                plt.scatter(x, y, alpha=0.6, label=f"{profile.title()}", 
                           color=colors[i % len(colors)], s=50)
        
        # Ligne de tendance globale
        all_x = [r["success_rate"] for r in self.simulation_results]
        all_y = [r["elo_change"] for r in self.simulation_results]
        z = np.polyfit(all_x, all_y, 1)
        p = np.poly1d(z)
        plt.plot(sorted(all_x), p(sorted(all_x)), "k--", alpha=0.8, linewidth=2)
        
        plt.xlabel("Taux de réussite (%)")
        plt.ylabel("Changement Elo")
        plt.title("Corrélation Performance vs Changement Elo")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.output_dir / "performance_correlation.png", dpi=300, bbox_inches='tight')
        plt.close()

    def _plot_difficulty_comparison(self) -> None:
        """Graphique de comparaison par difficulté"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Graphique 1: Elo moyen par difficulté
        difficulties = []
        avg_elos = []
        for difficulty in self.difficulties:
            diff_data = [r["final_elo"] for r in self.simulation_results if r["difficulty"] == difficulty.name]
            if diff_data:
                difficulties.append(f"{difficulty.name}\n(x{difficulty.xp_factor})")
                avg_elos.append(statistics.mean(diff_data))
        
        ax1.bar(difficulties, avg_elos, color=['lightgreen', 'gold', 'lightcoral'])
        ax1.set_ylabel("Elo Final Moyen")
        ax1.set_title("Elo Moyen par Difficulté")
        ax1.grid(True, alpha=0.3)
        
        # Graphique 2: Distribution XP par difficulté
        for difficulty in self.difficulties:
            diff_data = [r["total_xp"] for r in self.simulation_results if r["difficulty"] == difficulty.name]
            if diff_data:
                ax2.hist(diff_data, alpha=0.7, label=f"{difficulty.name} (x{difficulty.xp_factor})", bins=15)
        
        ax2.set_xlabel("XP Total")
        ax2.set_ylabel("Nombre d'utilisateurs")
        ax2.set_title("Distribution des XP par Difficulté")
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / "difficulty_comparison.png", dpi=300, bbox_inches='tight')
        plt.close()

    def save_results(self) -> None:
        """Sauvegarde les résultats détaillés"""
        if not SIMULATION_CONFIG["save_detailed_results"]:
            return
        
        print(f"\n💾 SAUVEGARDE DES RÉSULTATS")
        
        # Données complètes
        full_data = {
            "simulation_config": SIMULATION_CONFIG,
            "user_profiles": USER_PROFILES,
            "difficulty_config": DIFFICULTY_CONFIG,
            "category_config": CATEGORY_CONFIG,
            "analysis_config": ANALYSIS_CONFIG,
            "timestamp": datetime.now().isoformat(),
            "results": self.simulation_results
        }
        
        # Sauvegarder JSON complet
        with open(self.output_dir / "complete_simulation_results.json", 'w', encoding='utf-8') as f:
            json.dump(full_data, f, indent=2, ensure_ascii=False, default=str)
        
        # Sauvegarder résumé CSV
        import csv
        with open(self.output_dir / "simulation_summary.csv", 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'username', 'profile', 'category', 'difficulty', 'difficulty_factor',
                'final_elo', 'elo_change', 'success_rate', 'total_xp', 'total_quizzes'
            ])
            writer.writeheader()
            for result in self.simulation_results:
                writer.writerow({
                    'username': result['username'],
                    'profile': result['profile'],
                    'category': result['category'],
                    'difficulty': result['difficulty'],
                    'difficulty_factor': result['difficulty_factor'],
                    'final_elo': round(result['final_elo'], 1),
                    'elo_change': round(result['elo_change'], 1),
                    'success_rate': round(result['success_rate'], 1),
                    'total_xp': round(result['total_xp'], 0),
                    'total_quizzes': result['total_quizzes']
                })
        
        print(f"   ✅ Résultats complets: complete_simulation_results.json")
        print(f"   ✅ Résumé CSV: simulation_summary.csv")

    def generate_report(self) -> None:
        """Génère un rapport final complet"""
        print(f"\n📋 RAPPORT FINAL DE SIMULATION")
        print("=" * 80)
        
        # Analyse complète
        analysis = self.analyze_results()
        
        # Sauvegarde
        self.save_results()
        
        # Visualisations
        if SIMULATION_CONFIG["generate_graphs"]:
            self.generate_visualizations()
        
        print(f"\n🎯 SIMULATION TERMINÉE AVEC SUCCÈS")
        print(f"📁 Tous les fichiers sont dans: {self.output_dir}")
        
        # Résumé final
        if analysis and "system_health" in analysis:
            health = analysis["system_health"]
            print(f"\n🏆 ÉVALUATION FINALE: {health.get('grade', 'Non évaluée')} ({health.get('score', 0)}/100)")
        
        # Ajouter un résumé explicatif détaillé
        self._generate_executive_summary(analysis)
    
    def _generate_executive_summary(self, analysis: Dict) -> None:
        """Génère un résumé explicatif pour décideurs"""
        print(f"\n" + "="*80)
        print("📋 RÉSUMÉ EXÉCUTIF - ANALYSE SYSTÈME ELO")
        print("="*80)
        
        if not analysis:
            print("❌ Données d'analyse insuffisantes")
            return
        
        global_stats = analysis.get("global_stats", {})
        correlation = analysis.get("correlation_analysis", {})
        profile_analysis = analysis.get("profile_analysis", {})
        health = analysis.get("system_health", {})
        
        # 1. ÉTAT ACTUEL DU SYSTÈME
        print(f"\n🎯 ÉTAT ACTUEL:")
        elo_range = global_stats.get("elo_range", 0)
        corr_value = correlation.get("correlation", 0)
        
        range_min = ANALYSIS_CONFIG["elo_range_min"]
        range_max = ANALYSIS_CONFIG["elo_range_max"]
        
        if elo_range < range_min:
            range_status = "😐 FAIBLE différenciation"
        elif elo_range <= range_max:
            range_status = "✅ BONNE différenciation" 
        else:
            range_status = "⚠️ TRÈS FORTE différenciation"
        
        if corr_value >= 0.8:
            corr_status = "🎯 EXCELLENTE corrélation"
        elif corr_value >= 0.7:
            corr_status = "✅ BONNE corrélation"
        elif corr_value >= 0.5:
            corr_status = "😐 CORRÉLATION MODÉRÉE"
        else:
            corr_status = "❌ CORRÉLATION FAIBLE"
        
        print(f"   • Range Elo: {elo_range:.0f} points → {range_status}")
        print(f"   • Corrélation: {corr_value:.3f} → {corr_status}")
        
        # 2. DIFFÉRENCIATION ENTRE NIVEAUX
        print(f"\n👥 DIFFÉRENCIATION DES PROFILS:")
        if profile_analysis:
            profiles_sorted = sorted(profile_analysis.items(), key=lambda x: x[1].get("avg_elo", 0), reverse=True)
            gaps = []
            for i in range(len(profiles_sorted) - 1):
                gap = profiles_sorted[i][1].get("avg_elo", 0) - profiles_sorted[i+1][1].get("avg_elo", 0)
                gaps.append(gap)
                print(f"   • {profiles_sorted[i][0].title()} → {profiles_sorted[i+1][0].title()}: {gap:.0f} points")
            
            avg_gap = statistics.mean(gaps) if gaps else 0
            min_gap_required = ANALYSIS_CONFIG["min_profile_gap"]
            
            if avg_gap < min_gap_required:
                gap_status = "❌ Écarts TROP FAIBLES"
                gap_advice = f"→ Augmenter facteur K pour atteindre {min_gap_required}+ points"
            elif avg_gap < min_gap_required * 1.5:
                gap_status = "😐 Écarts MODÉRÉS"
                gap_advice = "→ Acceptable mais peut être optimisé"
            else:
                gap_status = "✅ Écarts APPROPRIÉS"
                gap_advice = "→ Bonne différenciation"
            
            print(f"   📊 Écart moyen: {avg_gap:.0f} points → {gap_status}")
            print(f"      {gap_advice}")
        
        # 3. RECOMMANDATIONS CONCRÈTES
        print(f"\n💡 RECOMMANDATIONS SYSTÈME ELO:")
        
        score = health.get("score", 0)
        if score >= 75:
            print("   🏆 SYSTÈME EXCELLENT - Maintenir la configuration actuelle")
            print("   ✨ Optionnel: Tests A/B pour optimisations mineures")
        elif score >= 60:
            print("   ✅ SYSTÈME BON - Quelques ajustements recommandés:")
            if corr_value < 0.75:
                print("      🔧 Améliorer corrélation: Revoir facteurs de difficulté")
            if elo_range < 250:
                print("      📈 Augmenter différenciation: Ajuster profils ou facteur K")
        elif score >= 40:
            print("   ⚠️ SYSTÈME MOYEN - Améliorations nécessaires:")
            if corr_value < 0.6:
                print("      🚨 PRIORITÉ 1: Revoir calcul Elo (corrélation faible)")
            if elo_range < 200:
                print("      🚨 PRIORITÉ 2: Augmenter différenciation")
            print("      📋 Réviser les facteurs de difficulté XP")
        else:
            print("   ❌ SYSTÈME PROBLÉMATIQUE - Refonte nécessaire:")
            print("      🔧 Revoir entièrement la logique de calcul Elo")
            print("      ⚙️ Ajuster tous les paramètres (K-factor, difficultés, XP)")
        
        # 4. PARAMÈTRES RECOMMANDÉS
        print(f"\n⚙️ PARAMÈTRES RECOMMANDÉS:")
        
        # Dynamique: extraire les facteurs depuis la configuration courante
        current_factors = ", ".join(
            f"{d.xp_factor}" for d in self.difficulties
        )
        print(f"   🎚️ Facteurs difficulté actuels: {current_factors}")
        
        if corr_value < 0.7 or elo_range < 250:
            print("   💡 Suggestions d'amélioration:")
            print("      • Facteurs XP: 1.0, 1.4, 1.8 (écart plus important)")
            print("      • Facteur K: Garder 40→20→10 (bon équilibre)")
            if corr_value < 0.6:
                print("      • Revoir formule expected_score() dans le domaine")
        else:
            print("   ✅ Configuration actuelle appropriée")
        
        # 5. IMPACT BUSINESS
        print(f"\n🎮 IMPACT GAMEPLAY:")
        
        if score >= 70:
            print("   🎯 ENGAGEMENT: Excellent - Progression motivante")
            print("   🏆 RÉTENTION: Forte - Système équilibré et fair")
        elif score >= 50:
            print("   😐 ENGAGEMENT: Bon - Progression visible")
            print("   📈 RÉTENTION: Modérée - Quelques frustrations possibles")
        else:
            print("   ❌ ENGAGEMENT: Risqué - Progression peu claire")
            print("   📉 RÉTENTION: Faible - Risque d'abandon utilisateurs")
        
        # 6. ACTIONS CONCRÈTES
        print(f"\n🎯 ACTIONS RECOMMANDÉES:")
        print("   1. 🔧 Appliquer les corrections identifiées")
        print("   2. 📊 Re-tester avec ce script après modifications")
        print("   3. 📈 Comparer les métriques avant/après")
        print("   4. 🎮 Tester en conditions réelles (A/B test)")
        print("   5. 📋 Monitorer les métriques d'engagement")
        
        print(f"\n" + "="*80)

# =============================================================================
# FONCTION PRINCIPALE
# =============================================================================

def main():
    """Fonction principale du script"""
    print("🎮 SIMULATEUR ELO - ARCHITECTURE CLEAN DOMAIN")
    print("=" * 60)
    print("🏗️  Utilisation des entités du domaine pour simulation réaliste")
    
    # Vérifications préliminaires
    if not MATPLOTLIB_AVAILABLE and SIMULATION_CONFIG["generate_graphs"]:
        print("⚠️  Note: matplotlib non disponible, graphiques désactivés")
    
    # Création et lancement de la simulation
    try:
        simulator = DomainEloSimulation()
        simulator.run_simulation()
        simulator.generate_report()
        
    except Exception as e:
        print(f"❌ Erreur lors de la simulation: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    # Support pour imports numpy si disponible (pour graphiques)
    try:
        import numpy as np
    except ImportError:
        # Implémentation basique si numpy non disponible
        class SimpleNumpy:
            @staticmethod
            def polyfit(x, y, degree):
                # Régression linéaire simple pour degree=1
                if degree != 1:
                    return [0, 0]
                n = len(x)
                sum_x = sum(x)
                sum_y = sum(y)
                sum_xy = sum(x[i] * y[i] for i in range(n))
                sum_x2 = sum(x[i] ** 2 for i in range(n))
                
                slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
                intercept = (sum_y - slope * sum_x) / n
                return [slope, intercept]
            
            @staticmethod
            def poly1d(coeffs):
                def poly_func(x):
                    if isinstance(x, list):
                        return [coeffs[0] * xi + coeffs[1] for xi in x]
                    return coeffs[0] * x + coeffs[1]
                return poly_func
        
        np = SimpleNumpy()
    
    exit_code = main()
    sys.exit(exit_code)