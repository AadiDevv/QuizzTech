#!/usr/bin/env python3
"""
ELO SIMULATION FRAMEWORK - DATA ENGINEERING APPROACH

Architecture orientée données avec métriques robustes, validation statistique
et monitoring en temps réel des performances système.

Author: Data Engineering Team
Version: 3.0 - Production Ready
"""

import sys
import os
import json
import random
import statistics
import math
import warnings
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Union, NamedTuple
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from enum import Enum
import logging

# Ajouter le backend au path pour importer les entités du domaine
backend_path = Path(__file__).parent.parent / "backend" / "src"
sys.path.insert(0, str(backend_path))

try:
    from domain.entities.user import User, UserStats, UserQuizAttempt
    from domain.entities.types import Category, Difficulty, Level
    DOMAIN_ENTITIES_AVAILABLE = True
    print("✅ Entités du domaine importées avec succès")
except ImportError as e:
    print(f"⚠️  Entités du domaine non disponibles: {e}")
    print("Utilisation de mock objects pour la simulation")
    DOMAIN_ENTITIES_AVAILABLE = False
    # Mock objects fallback
    class User:
        def __init__(self, id, username, email, is_active=True):
            self.id = id
            self.username = username
            self.email = email
            self.is_active = is_active
    
    class UserStats:
        def __init__(self, id, user, category, difficulty, total_quizzes, total_questions, 
                     total_correct_answers, total_xp, level, total_time_spent, elo_rating):
            self.id = id
            self.user = user
            self.category = category
            self.difficulty = difficulty
            self.total_quizzes = total_quizzes
            self.total_questions = total_questions
            self.total_correct_answers = total_correct_answers
            self.total_xp = total_xp
            self.level = level
            self.total_time_spent = total_time_spent
            self.elo_rating = elo_rating
            
        def K_factor(self):
            return 30.0  # Valeur par défaut
            
        def expected_score(self):
            difficulty_rating = 1500 + (self.difficulty.xp_factor - 1.0) * 200
            return 1.0 / (1.0 + 10 ** ((difficulty_rating - self.elo_rating) / 400.0))
            
        def difficulty_rating(self):
            return 1500 + (self.difficulty.xp_factor - 1.0) * 200

# Configuration du logging
def setup_logging(log_level=logging.INFO):
    """Configuration du système de logging professionnel"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Format détaillé pour le logging
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    # Handler pour fichier avec rotation
    file_handler = logging.FileHandler(log_dir / 'elo_simulation.log')
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)
    
    # Handler pour console (plus concis)
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.INFO)
    
    # Configuration du logger principal
    logger = logging.getLogger('elo_simulator')
    logger.setLevel(log_level)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

# =============================================================================
# CONFIGURATION DATA-DRIVEN
# =============================================================================

@dataclass
class SimulationConfig:
    """Configuration typée et validée pour la simulation"""
    users_per_profile: int = 8
    attempts_per_user: int = 50
    questions_per_quiz: int = 15
    random_seed: int = 42
    confidence_level: float = 0.95  # Pour intervalles de confiance
    min_correlation_samples: int = 30  # Minimum pour corrélations fiables
    
    # Métriques business
    target_retention_weeks: int = 4
    target_engagement_rate: float = 0.75
    
    # Outputs
    save_detailed_results: bool = True
    generate_graphs: bool = True
    output_dir: str = "simulation_results"
    clean_before_run: bool = True  # Nettoyer avant nouvelle simulation
    
    def __post_init__(self):
        """Validation automatique des paramètres"""
        if self.users_per_profile < 5:
            warnings.warn("users_per_profile < 5 peut donner des statistiques peu fiables")
            logger.warning(f"Taille d'échantillon faible: {self.users_per_profile} par profil")
        
        if self.attempts_per_user < 20:
            warnings.warn("attempts_per_user < 20 peut ne pas montrer la convergence")
            logger.warning(f"Nombre de tentatives faible: {self.attempts_per_user}")
        
        if self.confidence_level <= 0 or self.confidence_level >= 1:
            raise ValueError("confidence_level doit être entre 0 et 1")
        
        logger.info(f"Configuration validée: {self.users_per_profile}×{self.attempts_per_user} simulations")

@dataclass
class UserProfile:
    """Profil utilisateur avec paramètres psychologiquement réalistes"""
    name: str
    base_success_rate: float
    variance: float
    learning_rate: float  # Pour courbe logarithmique
    plateau_factor: float  # Limite d'apprentissage
    consistency: float    # Stabilité dans le temps
    engagement_decay: float  # Baisse motivation dans le temps
    description: str
    
    def __post_init__(self):
        """Validation des paramètres du profil"""
        if not (0 <= self.base_success_rate <= 1):
            raise ValueError(f"base_success_rate invalide: {self.base_success_rate}")
        if self.variance < 0:
            raise ValueError(f"variance ne peut être négative: {self.variance}")
        if self.learning_rate < 0:
            raise ValueError(f"learning_rate ne peut être négative: {self.learning_rate}")
    
    def get_performance_at_attempt(self, attempt_num: int, difficulty_factor: float = 1.0) -> float:
        """
        Calcule la performance à une tentative donnée avec réalisme psychologique
        
        Modèle intégrant:
        - Courbe d'apprentissage logarithmique avec plateau
        - Effet de la difficulté non-linéaire
        - Décroissance de l'engagement dans le temps
        - Variance dynamique diminuant avec l'expérience
        """
        # Courbe d'apprentissage logarithmique avec plateau réaliste
        # Utilise 1 - exp(-rate * x) pour approche asymptotique
        base_improvement = self.plateau_factor * (1 - math.exp(-self.learning_rate * attempt_num))
        current_skill = min(0.98, self.base_success_rate + base_improvement)
        
        # Effet de la difficulté (non-linéaire pour plus de réalisme)
        # Les difficultés élevées ont un impact disproportionné
        # Utiliser abs() pour éviter nombres complexes avec valeurs négatives
        difficulty_diff = difficulty_factor - 1.0
        difficulty_penalty = abs(difficulty_diff) ** 1.2 * 0.15
        # Si difficulté < 1.0 (facile), c'est un bonus au lieu d'un malus
        if difficulty_diff < 0:
            adjusted_skill = min(0.98, current_skill + difficulty_penalty)
        else:
            adjusted_skill = max(0.05, current_skill - difficulty_penalty)
        
        # Facteur d'engagement (décroît légèrement avec le temps)
        # Simule la fatigue ou la démotivation progressive
        engagement = max(0.7, 1.0 - self.engagement_decay * attempt_num / 100)
        
        # Variance dynamique (diminue avec l'expérience)
        # Les utilisateurs deviennent plus consistants
        dynamic_variance = self.variance * max(0.3, 1.0 - attempt_num / 200)
        
        # Performance finale avec bruit réaliste
        final_performance = adjusted_skill * engagement
        
        # S'assurer que tous les paramètres sont des float réels
        if not isinstance(final_performance, (int, float)) or not isinstance(dynamic_variance, (int, float)):
            # Fallback sécurisé si calculs produisent des complexes
            final_performance = float(self.base_success_rate)
            dynamic_variance = float(self.variance)
        
        noisy_performance = random.gauss(final_performance, dynamic_variance)
        
        # S'assurer que le résultat est un float réel
        if not isinstance(noisy_performance, (int, float)):
            noisy_performance = float(self.base_success_rate)
        
        return max(0.0, min(1.0, noisy_performance))

class MetricType(Enum):
    """Types de métriques pour catégorisation et analyse"""
    CORRELATION = "correlation"
    DISTRIBUTION = "distribution"  
    CONVERGENCE = "convergence"
    BUSINESS = "business"
    STATISTICAL = "statistical"

@dataclass
class MetricResult:
    """Résultat d'une métrique avec métadonnées statistiques complètes"""
    name: str
    value: float
    metric_type: MetricType
    confidence_interval: Tuple[float, float]
    sample_size: int
    is_significant: bool
    interpretation: str
    recommendation: str
    p_value: Optional[float] = None
    effect_size: Optional[float] = None

# =============================================================================
# PROFILS UTILISATEURS RÉALISTES
# =============================================================================

USER_PROFILES = {
    "expert": UserProfile(
        name="expert",
        base_success_rate=0.88,
        variance=0.06,
        learning_rate=0.01,   # Apprend lentement (déjà expert)
        plateau_factor=0.07,  # Marge d'amélioration limitée
        consistency=0.95,     # Très stable
        engagement_decay=0.02,
        description="Expert technique - Performance élevée et stable"
    ),
    "competent": UserProfile(
        name="competent",
        base_success_rate=0.72,
        variance=0.11,
        learning_rate=0.08,   # Apprentissage modéré
        plateau_factor=0.18,  # Bonne marge de progression
        consistency=0.80,
        engagement_decay=0.03,
        description="Développeur expérimenté - Progression constante"
    ),
    "intermediate": UserProfile(
        name="intermediate", 
        base_success_rate=0.58,
        variance=0.15,
        learning_rate=0.12,   # Apprend assez vite
        plateau_factor=0.25,  # Forte progression possible
        consistency=0.65,
        engagement_decay=0.04,
        description="Développeur intermédiaire - Forte courbe d'apprentissage"
    ),
    "novice": UserProfile(
        name="novice",
        base_success_rate=0.35,
        variance=0.18,
        learning_rate=0.15,   # Apprend rapidement au début
        plateau_factor=0.35,  # Très forte progression possible
        consistency=0.50,     # Variable
        engagement_decay=0.06,
        description="Débutant motivé - Progression rapide mais variable"
    ),
    "struggling": UserProfile(
        name="struggling",
        base_success_rate=0.22,
        variance=0.20,
        learning_rate=0.05,   # Apprend difficilement
        plateau_factor=0.20,  # Progression limitée
        consistency=0.40,     # Très variable
        engagement_decay=0.08, # Se décourage
        description="Débutant en difficulté - Progression lente et découragement"
    )
}

DIFFICULTY_CONFIG = {
    "facile": {"id": 1, "name": "Facile", "xp_factor": 0.8},
    "moyen": {"id": 2, "name": "Moyen", "xp_factor": 1.0},
    "difficile": {"id": 3, "name": "Difficile", "xp_factor": 1.3}
}

CATEGORY_CONFIG = {
    "python": {"id": 1, "name": "Python", "source": "python"},
    "javascript": {"id": 2, "name": "JavaScript", "source": "javascript"},
    "docker": {"id": 3, "name": "Docker", "source": "docker"}
}

# =============================================================================
# FRAMEWORK D'ANALYSE STATISTIQUE
# =============================================================================

class StatisticalAnalyzer:
    """Analyseur statistique robuste avec tests de significativité"""
    
    def __init__(self, confidence_level: float = 0.95):
        self.confidence_level = confidence_level
        self.alpha = 1 - confidence_level
        self.z_critical = 1.96  # Pour 95% de confiance (approximation normale)
        
        logger.debug(f"StatisticalAnalyzer initialisé avec niveau de confiance: {confidence_level}")
        
    def pearson_correlation(self, x: List[float], y: List[float]) -> MetricResult:
        """
        Calcule la corrélation de Pearson avec intervalle de confiance et test de significativité
        
        Utilise la transformation Fisher pour l'intervalle de confiance:
        z = 0.5 * ln((1+r)/(1-r))
        """
        if len(x) != len(y):
            raise ValueError("Les listes x et y doivent avoir la même longueur")
        
        if len(x) < 10:
            logger.warning(f"Échantillon très petit pour corrélation: n={len(x)}")
            return MetricResult(
                name="pearson_correlation",
                value=0.0,
                metric_type=MetricType.CORRELATION,
                confidence_interval=(0.0, 0.0),
                sample_size=len(x),
                is_significant=False,
                interpretation="Échantillon trop petit pour analyse fiable",
                recommendation="Augmenter la taille d'échantillon à au moins 30",
                p_value=1.0
            )
        
        # Calcul de la corrélation de Pearson
        n = len(x)
        mean_x, mean_y = statistics.mean(x), statistics.mean(y)
        
        numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        sum_sq_x = sum((x[i] - mean_x) ** 2 for i in range(n))
        sum_sq_y = sum((y[i] - mean_y) ** 2 for i in range(n))
        
        if sum_sq_x == 0 or sum_sq_y == 0:
            logger.warning("Variance nulle détectée - corrélation indéfinie")
            correlation = 0.0
        else:
            correlation = numerator / math.sqrt(sum_sq_x * sum_sq_y)
        
        # Intervalle de confiance via transformation Fisher
        if abs(correlation) < 0.99:  # Éviter division par zéro
            z = 0.5 * math.log((1 + correlation) / (1 - correlation))
            se = 1 / math.sqrt(n - 3)
            
            z_lower = z - self.z_critical * se
            z_upper = z + self.z_critical * se
            
            # Transformation inverse
            ci_lower = (math.exp(2 * z_lower) - 1) / (math.exp(2 * z_lower) + 1)
            ci_upper = (math.exp(2 * z_upper) - 1) / (math.exp(2 * z_upper) + 1)
        else:
            ci_lower = ci_upper = correlation
        
        # Test de significativité (test t)
        if abs(correlation) < 1:
            t_stat = correlation * math.sqrt((n - 2) / (1 - correlation ** 2))
            # p-value approximative pour test bilatéral
            p_value = 2 * (1 - self._student_t_cdf(abs(t_stat), n - 2))
        else:
            t_stat = float('inf')
            p_value = 0.0
        
        is_significant = p_value < self.alpha
        
        # Interprétation qualitative
        abs_corr = abs(correlation)
        if abs_corr >= 0.9:
            strength = "très forte"
        elif abs_corr >= 0.7:
            strength = "forte"
        elif abs_corr >= 0.5:
            strength = "modérée"
        elif abs_corr >= 0.3:
            strength = "faible"
        else:
            strength = "très faible"
        
        direction = "positive" if correlation > 0 else "négative"
        interpretation = f"Corrélation {strength} {direction} (r={correlation:.3f})"
        
        # Recommandations basées sur la force de corrélation
        if abs_corr < 0.3:
            recommendation = "Système peu prédictif - Revoir la logique Elo fondamentalement"
        elif abs_corr < 0.6:
            recommendation = "Corrélation acceptable mais améliorable - Ajuster paramètres"
        elif abs_corr < 0.8:
            recommendation = "Bonne corrélation - Système fonctionnel, optimisations mineures"
        else:
            recommendation = "Excellente corrélation - Système optimal, maintenir configuration"
        
        logger.info(f"Corrélation calculée: r={correlation:.3f}, p={p_value:.4f}, n={n}")
        
        return MetricResult(
            name="pearson_correlation",
            value=correlation,
            metric_type=MetricType.CORRELATION,
            confidence_interval=(ci_lower, ci_upper),
            sample_size=n,
            is_significant=is_significant,
            interpretation=interpretation,
            recommendation=recommendation,
            p_value=p_value,
            effect_size=abs_corr  # L'effet size est la valeur absolue de r
        )
    
    def _student_t_cdf(self, t: float, df: int) -> float:
        """Approximation de la CDF de la distribution t de Student"""
        # Approximation simple pour df > 30 (distribution normale)
        if df > 30:
            return self._normal_cdf(t)
        
        # Approximation pour df plus petits (formule simplifiée)
        x = df / (df + t**2)
        return 0.5 + (t / math.sqrt(df)) * (1 - x/2) * 0.5
    
    def _normal_cdf(self, x: float) -> float:
        """Approximation de la CDF de la distribution normale standard"""
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))
    
    def distribution_analysis(self, values: List[float], name: str) -> Dict[str, MetricResult]:
        """Analyse statistique complète d'une distribution"""
        if not values:
            logger.warning(f"Aucune valeur pour l'analyse de distribution: {name}")
            return {}
        
        n = len(values)
        mean_val = statistics.mean(values)
        
        # Calculs statistiques de base
        if n > 1:
            std_val = statistics.stdev(values)
            se = std_val / math.sqrt(n)
            margin = self.z_critical * se
            ci_mean = (mean_val - margin, mean_val + margin)
        else:
            std_val = 0
            ci_mean = (mean_val, mean_val)
        
        median_val = statistics.median(values)
        min_val, max_val = min(values), max(values)
        
        # Calcul du skewness (asymétrie)
        if std_val > 0:
            skewness = sum((x - mean_val)**3 for x in values) / (n * std_val**3)
        else:
            skewness = 0
        
        # Coefficient de variation
        cv = std_val / mean_val if mean_val != 0 else float('inf')
        
        results = {}
        
        # Métrique: Moyenne
        results["mean"] = MetricResult(
            name=f"{name}_mean",
            value=mean_val,
            metric_type=MetricType.DISTRIBUTION,
            confidence_interval=ci_mean,
            sample_size=n,
            is_significant=True,
            interpretation=f"Moyenne: {mean_val:.2f} ± {margin:.2f}",
            recommendation="Analyser la cohérence avec les objectifs métier"
        )
        
        # Métrique: Écart-type
        stability_assessment = "Très stable" if cv < 0.1 else "Stable" if cv < 0.3 else "Variable" if cv < 0.6 else "Très variable"
        
        results["std"] = MetricResult(
            name=f"{name}_std",
            value=std_val,
            metric_type=MetricType.DISTRIBUTION,
            confidence_interval=(std_val * 0.8, std_val * 1.2),  # Approximation
            sample_size=n,
            is_significant=std_val > 0,
            interpretation=f"Variabilité: {stability_assessment} (CV={cv:.2f})",
            recommendation="Évaluer si la variabilité est appropriée pour le contexte"
        )
        
        # Métrique: Asymétrie
        results["skewness"] = MetricResult(
            name=f"{name}_skewness",
            value=skewness,
            metric_type=MetricType.DISTRIBUTION,
            confidence_interval=(skewness - 0.1, skewness + 0.1),
            sample_size=n,
            is_significant=abs(skewness) > 0.5,
            interpretation=f"Distribution {'asymétrique' if abs(skewness) > 0.5 else 'symétrique'}",
            recommendation="Distribution normale préférable pour métriques robustes"
        )
        
        logger.debug(f"Analyse distribution {name}: μ={mean_val:.2f}, σ={std_val:.2f}, skew={skewness:.2f}")
        
        return results

# =============================================================================
# ANALYSEUR SPÉCIALISÉ ELO
# =============================================================================

class EloSystemAnalyzer:
    """Analyseur spécialisé pour systèmes Elo avec métriques business"""
    
    def __init__(self, config: SimulationConfig):
        self.config = config
        self.stats_analyzer = StatisticalAnalyzer(config.confidence_level)
        logger.info("EloSystemAnalyzer initialisé")
        
    def analyze_elo_effectiveness(self, simulation_results: List[Dict]) -> Dict[str, MetricResult]:
        """Analyse complète de l'efficacité du système Elo"""
        logger.info("Démarrage analyse d'efficacité Elo")
        results = {}
        
        if not simulation_results:
            logger.error("Aucun résultat de simulation fourni")
            return results
        
        # 1. Corrélation performance récente vs Elo final
        logger.debug("Calcul corrélation performance-Elo")
        recent_performance = []
        final_elos = []
        
        for user in simulation_results:
            attempt_details = user.get("attempt_details", [])
            if len(attempt_details) >= 10:
                # Performance sur les 10 dernières tentatives
                last_attempts = attempt_details[-10:]
                recent_perf = statistics.mean([a["performance"] for a in last_attempts])
                recent_performance.append(recent_perf)
                final_elos.append(user["final_elo"])
        
        if len(recent_performance) >= self.config.min_correlation_samples:
            results["performance_elo_correlation"] = self.stats_analyzer.pearson_correlation(
                recent_performance, final_elos
            )
            logger.info(f"Corrélation performance-Elo: r={results['performance_elo_correlation'].value:.3f}")
        else:
            logger.warning(f"Échantillon insuffisant pour corrélation: {len(recent_performance)} < {self.config.min_correlation_samples}")
        
        # 2. Analyse de la différenciation des profils
        logger.debug("Analyse différenciation profils")
        profile_elos = defaultdict(list)
        for user in simulation_results:
            profile_elos[user["profile"]].append(user["final_elo"])
        
        # Calculer la séparation entre profils
        profile_means = {p: statistics.mean(elos) for p, elos in profile_elos.items() if elos}
        sorted_profiles = sorted(profile_means.items(), key=lambda x: x[1])
        
        if len(sorted_profiles) >= 2:
            separations = []
            for i in range(len(sorted_profiles) - 1):
                sep = sorted_profiles[i+1][1] - sorted_profiles[i][1]
                separations.append(sep)
            
            avg_separation = statistics.mean(separations)
            min_separation = min(separations)
            total_range = sorted_profiles[-1][1] - sorted_profiles[0][1]
            separation_ratio = avg_separation / total_range if total_range > 0 else 0
            
            # Évaluation de la qualité de séparation
            if separation_ratio > 0.20:
                quality = "Excellente"
                recommendation = "Différenciation optimale - Maintenir paramètres"
            elif separation_ratio > 0.15:
                quality = "Bonne"
                recommendation = "Différenciation satisfaisante - Optimisations mineures possibles"
            elif separation_ratio > 0.10:
                quality = "Acceptable"
                recommendation = "Différenciation modérée - Considérer ajustement facteur K"
            else:
                quality = "Insuffisante"
                recommendation = "Différenciation faible - Revoir paramètres système"
            
            results["profile_separation"] = MetricResult(
                name="profile_separation",
                value=avg_separation,
                metric_type=MetricType.STATISTICAL,
                confidence_interval=(min_separation, max(separations)),
                sample_size=len(separations),
                is_significant=min_separation > 30,  # Seuil minimum de 30 points
                interpretation=f"Séparation {quality}: {avg_separation:.1f} points (ratio: {separation_ratio:.2f})",
                recommendation=recommendation,
                effect_size=separation_ratio
            )
            
            logger.info(f"Séparation profils: {avg_separation:.1f} points (qualité: {quality})")
        
        # 3. Analyse de convergence et stabilité
        logger.debug("Analyse convergence système")
        convergence_scores = []
        trend_scores = []
        
        for user in simulation_results:
            elo_history = user.get("elo_history", [])
            if len(elo_history) >= 20:
                # Volatilité sur les 20 derniers points
                recent_elos = elo_history[-20:]
                volatility = statistics.stdev(recent_elos) if len(recent_elos) > 1 else 0
                convergence_scores.append(volatility)
                
                # Analyse de tendance (première vs seconde moitié)
                mid = len(recent_elos) // 2
                first_half = statistics.mean(recent_elos[:mid])
                second_half = statistics.mean(recent_elos[mid:])
                trend = abs(second_half - first_half)
                trend_scores.append(trend)
        
        if convergence_scores:
            avg_volatility = statistics.mean(convergence_scores)
            avg_trend = statistics.mean(trend_scores) if trend_scores else 0
            
            # Évaluation de la stabilité
            if avg_volatility < 10:
                stability = "Excellent"
                stability_rec = "Système très stable - Configuration optimale"
            elif avg_volatility < 20:
                stability = "Bon"
                stability_rec = "Système stable - Surveillance continue"
            elif avg_volatility < 35:
                stability = "Modéré"
                stability_rec = "Stabilité acceptable - Considérer ajustement facteur K"
            else:
                stability = "Faible"
                stability_rec = "Système instable - Réduire facteur K ou revoir logique"
            
            results["convergence_volatility"] = MetricResult(
                name="convergence_volatility",
                value=avg_volatility,
                metric_type=MetricType.CONVERGENCE,
                confidence_interval=(min(convergence_scores), max(convergence_scores)),
                sample_size=len(convergence_scores),
                is_significant=avg_volatility < 25,  # Seuil de stabilité acceptable
                interpretation=f"Stabilité: {stability} (volatilité: {avg_volatility:.1f} pts, tendance: {avg_trend:.1f})",
                recommendation=stability_rec,
                effect_size=avg_volatility / 50  # Normalisation effet
            )
            
            logger.info(f"Convergence: volatilité={avg_volatility:.1f}, stabilité={stability}")
        
        logger.info(f"Analyse Elo terminée: {len(results)} métriques calculées")
        return results

# =============================================================================
# SIMULATEUR PRINCIPAL
# =============================================================================

class AdvancedEloSimulator:
    """Simulateur Elo avec approche data engineering de niveau production"""
    
    def __init__(self, config: SimulationConfig = None):
        self.config = config or SimulationConfig()
        self.analyzer = EloSystemAnalyzer(self.config)
        
        # Initialisation reproductible
        random.seed(self.config.random_seed)
        logger.info(f"Seed aléatoire fixé: {self.config.random_seed}")
        
        # Setup domaine entities ou mock objects
        self.categories = self._create_categories()
        self.difficulties = self._create_difficulties()
        self.level = self._create_default_level()
        
        # Résultats et métriques
        self.simulation_results = []
        self.metrics = {}
        self.execution_stats = {
            "start_time": None,
            "end_time": None,
            "total_users": 0,
            "total_attempts": 0
        }
        
        # Configuration output avec nettoyage optionnel
        self.output_dir = Path(self.config.output_dir)
        if self.config.clean_before_run and self.output_dir.exists():
            self._clean_output_directory()
        self.output_dir.mkdir(exist_ok=True)
        
        logger.info(f"AdvancedEloSimulator initialisé")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info(f"Configuration: {self.config.users_per_profile}×{self.config.attempts_per_user}")
    
    def _clean_output_directory(self):
        """Nettoie le dossier de sortie avant une nouvelle simulation"""
        import shutil
        import subprocess
        logger.info(f"🧹 Nettoyage du dossier: {self.output_dir}")
        
        # Option 1: Utiliser le script de nettoyage s'il existe
        clean_script = Path(__file__).parent / "clean_results.sh"
        if clean_script.exists():
            try:
                result = subprocess.run(
                    ["bash", str(clean_script)], 
                    capture_output=True, 
                    text=True, 
                    timeout=30
                )
                if result.returncode == 0:
                    logger.info("✅ Nettoyage via script clean_results.sh réussi")
                    return
                else:
                    logger.warning(f"Script de nettoyage a échoué: {result.stderr}")
            except (subprocess.TimeoutExpired, subprocess.SubprocessError) as e:
                logger.warning(f"Erreur d'exécution du script: {e}")
        
        # Option 2: Nettoyage manuel (fallback)
        try:
            if self.output_dir.exists():
                shutil.rmtree(self.output_dir)
                logger.info(f"✅ Dossier {self.output_dir} nettoyé manuellement")
        except FileNotFoundError:
            logger.debug(f"Dossier {self.output_dir} n'existait pas")
        except Exception as e:
            logger.warning(f"Erreur lors du nettoyage manuel: {e}")
    
    @classmethod
    def clean_all_results(cls):
        """Méthode utilitaire pour nettoyer tous les résultats de simulation"""
        import subprocess
        logger.info("🧹 Nettoyage complet de tous les résultats de simulation")
        
        clean_script = Path(__file__).parent / "clean_results.sh"
        if clean_script.exists():
            try:
                result = subprocess.run(
                    ["bash", str(clean_script)], 
                    capture_output=True, 
                    text=True, 
                    timeout=30
                )
                if result.returncode == 0:
                    print("✅ Nettoyage complet réussi")
                    print(result.stdout)
                else:
                    print(f"❌ Erreur de nettoyage: {result.stderr}")
            except Exception as e:
                print(f"❌ Erreur d'exécution du script: {e}")
        else:
            print(f"❌ Script clean_results.sh non trouvé dans: {clean_script.parent}")
    
    def _create_categories(self):
        """Crée les catégories (entités domaine ou mock)"""
        if DOMAIN_ENTITIES_AVAILABLE:
            return [
                Category(id=cfg["id"], name=cfg["name"], source=cfg["source"], isTag=False, external_id=None)
                for cfg in CATEGORY_CONFIG.values()
            ]
        else:
            # Mock objects
            from types import SimpleNamespace
            return [
                SimpleNamespace(id=cfg["id"], name=cfg["name"], source=cfg["source"])
                for cfg in CATEGORY_CONFIG.values()
            ]
    
    def _create_difficulties(self):
        """Crée les difficultés (entités domaine ou mock)"""
        if DOMAIN_ENTITIES_AVAILABLE:
            return [
                Difficulty(id=cfg["id"], name=cfg["name"], xp_factor=cfg["xp_factor"])
                for cfg in DIFFICULTY_CONFIG.values()
            ]
        else:
            # Mock objects
            from types import SimpleNamespace
            return [
                SimpleNamespace(id=cfg["id"], name=cfg["name"], xp_factor=cfg["xp_factor"])
                for cfg in DIFFICULTY_CONFIG.values()
            ]
    
    def _create_default_level(self):
        """Crée un niveau par défaut (entité domaine ou mock)"""
        if DOMAIN_ENTITIES_AVAILABLE:
            return Level(id=1, name="Débutant", min_xp=0, max_xp=1000)
        else:
            from types import SimpleNamespace
            return SimpleNamespace(id=1, name="Débutant", min_xp=0, max_xp=1000)
    
    def run_comprehensive_simulation(self) -> Dict:
        """Lance une simulation complète avec monitoring des performances"""
        logger.info("🚀 Démarrage simulation Elo avancée")
        self.execution_stats["start_time"] = datetime.now()
        
        try:
            # Phase 1: Génération des données utilisateur
            logger.info("Phase 1: Génération des utilisateurs simulés")
            self._generate_user_simulations()
            
            # Phase 2: Analyse statistique approfondie
            logger.info("Phase 2: Analyse statistique des résultats")
            self.metrics = self.analyzer.analyze_elo_effectiveness(self.simulation_results)
            
            # Phase 3: Calcul des métriques business
            logger.info("Phase 3: Calcul des métriques business")
            business_metrics = self._calculate_business_metrics()
            self.metrics.update(business_metrics)
            
            # Phase 4: Métriques de distribution
            logger.info("Phase 4: Analyse des distributions")
            distribution_metrics = self._calculate_distribution_metrics()
            self.metrics.update(distribution_metrics)
            
            self.execution_stats["end_time"] = datetime.now()
            duration = self.execution_stats["end_time"] - self.execution_stats["start_time"]
            
            logger.info(f"✅ Simulation terminée en {duration.total_seconds():.1f}s")
            logger.info(f"📊 {len(self.metrics)} métriques calculées")
            
            # Phase 5: Génération du rapport final
            return self._generate_comprehensive_report()
            
        except Exception as e:
            logger.error(f"Erreur durant la simulation: {e}", exc_info=True)
            raise
    
    def _generate_user_simulations(self):
        """Génère les simulations d'utilisateurs avec monitoring détaillé"""
        user_id = 1
        
        total_users = (len(USER_PROFILES) * len(self.categories) * 
                      len(self.difficulties) * self.config.users_per_profile)
        
        self.execution_stats["total_users"] = total_users
        logger.info(f"Génération de {total_users} utilisateurs simulés")
        
        progress_interval = max(1, total_users // 20)  # 20 points de progression
        
        for profile_name, profile in USER_PROFILES.items():
            logger.debug(f"Simulation profil: {profile_name}")
            
            for category in self.categories:
                for difficulty in self.difficulties:
                    for user_num in range(self.config.users_per_profile):
                        try:
                            user_result = self._simulate_single_user(
                                user_id, profile_name, profile, category, difficulty, user_num
                            )
                            self.simulation_results.append(user_result)
                            
                            # Monitoring du progrès
                            if user_id % progress_interval == 0:
                                progress = (user_id / total_users) * 100
                                logger.info(f"📈 Progrès: {progress:.1f}% ({user_id}/{total_users})")
                            
                            user_id += 1
                            
                        except Exception as e:
                            logger.error(f"Erreur simulation utilisateur {user_id}: {e}")
                            user_id += 1  # Continue malgré l'erreur
        
        self.execution_stats["total_attempts"] = sum(
            len(user.get("attempt_details", [])) for user in self.simulation_results
        )
        
        logger.info(f"✅ {len(self.simulation_results)} utilisateurs simulés")
        logger.info(f"🎯 {self.execution_stats['total_attempts']} tentatives générées")
    
    def _simulate_single_user(self, user_id: int, profile_name: str, profile: UserProfile,
                            category, difficulty, user_num: int) -> Dict:
        """Simule un utilisateur complet avec logique Elo réaliste"""
        
        username = f"{profile_name}_{category.name}_{difficulty.name}_{user_num+1}"
        
        # Initialisation
        current_elo = 1500.0  # Rating Elo initial standard
        total_xp = 0.0
        elo_history = [current_elo]
        attempt_details = []
        
        # Simulation des tentatives avec évolution réaliste
        for attempt_num in range(self.config.attempts_per_user):
            # Performance basée sur le profil psychologique
            performance = profile.get_performance_at_attempt(attempt_num, difficulty.xp_factor)
            correct_answers = max(0, min(self.config.questions_per_quiz,
                                       int(performance * self.config.questions_per_quiz + 0.5)))
            
            # Calcul XP avec facteur de difficulté
            base_xp = correct_answers * 10 * difficulty.xp_factor
            total_xp += base_xp
            
            # Utiliser TOUTES les méthodes du domaine pour être 100% dynamique
            # Créer un UserStats complet avec vos vraies entités
            temp_user = User(
                id=user_id,
                username=username,
                email=f"{username}@simulation.test",
                is_active=True
            )
            
            temp_user_stats = UserStats(
                id=None,
                user=temp_user,
                category=category,
                difficulty=difficulty,
                total_quizzes=attempt_num + 1,  # +1 car attempt_num commence à 0
                total_questions=(attempt_num + 1) * self.config.questions_per_quiz,
                total_correct_answers=correct_answers,
                total_xp=total_xp,
                level=self.level,
                total_time_spent=0,
                elo_rating=current_elo
            )
            
            # Utiliser vos vraies méthodes du domaine !
            expected_score = temp_user_stats.expected_score()      # Votre vraie logique
            difficulty_rating = temp_user_stats.difficulty_rating()  # Votre vraie logique
            k_factor = temp_user_stats.K_factor()                 # Votre vraie logique
            
            actual_score = performance
            
            # Calcul du changement Elo avec votre vraie logique
            elo_change = k_factor * (actual_score - expected_score)
            current_elo += elo_change
            
            # Contraintes réalistes sur l'Elo
            current_elo = max(800, min(2800, current_elo))  # Bornes réalistes
            
            # Historique détaillé
            elo_history.append(current_elo)
            attempt_details.append({
                "attempt_num": attempt_num + 1,
                "correct": correct_answers,
                "performance": performance * 100,
                "xp_earned": base_xp,
                "elo_after": current_elo,
                "elo_change": elo_change,
                "expected_score": expected_score,
                "k_factor": k_factor
            })
        
        # Calcul des métriques finales
        final_performance = statistics.mean([a["performance"] for a in attempt_details[-10:]])
        total_correct = sum(a["correct"] for a in attempt_details)
        success_rate = (total_correct / (self.config.attempts_per_user * self.config.questions_per_quiz)) * 100
        
        return {
            "user_id": user_id,
            "username": username,
            "profile": profile_name,
            "category": category.name,
            "difficulty": difficulty.name,
            "difficulty_factor": difficulty.xp_factor,
            "initial_elo": 1500.0,
            "final_elo": current_elo,
            "elo_change": current_elo - 1500.0,
            "total_attempts": self.config.attempts_per_user,
            "total_questions": self.config.attempts_per_user * self.config.questions_per_quiz,
            "total_correct": total_correct,
            "success_rate": success_rate,
            "total_xp": total_xp,
            "final_performance": final_performance,
            "elo_history": elo_history,
            "attempt_details": attempt_details
        }
    
    def _calculate_business_metrics(self) -> Dict[str, MetricResult]:
        """Calcule les métriques business critiques"""
        logger.debug("Calcul métriques business")
        business_metrics = {}
        
        if not self.simulation_results:
            logger.warning("Aucun résultat pour métriques business")
            return business_metrics
        
        # 1. Taux de progression (utilisateurs qui s'améliorent significativement)
        significant_improvement_threshold = 50  # Points Elo
        improving_users = sum(1 for user in self.simulation_results 
                            if user["elo_change"] > significant_improvement_threshold)
        progression_rate = improving_users / len(self.simulation_results)
        
        # Évaluation qualitative
        if progression_rate > 0.8:
            prog_quality = "Excellent"
            prog_rec = "Système très motivant - Maintenir configuration"
        elif progression_rate > 0.6:
            prog_quality = "Bon"
            prog_rec = "Progression satisfaisante - Optimisations mineures"
        elif progression_rate > 0.4:
            prog_quality = "Modéré"
            prog_rec = "Améliorer onboarding et courbe d'apprentissage"
        else:
            prog_quality = "Faible"
            prog_rec = "Revoir fondamentalement le système de progression"
        
        business_metrics["progression_rate"] = MetricResult(
            name="progression_rate",
            value=progression_rate,
            metric_type=MetricType.BUSINESS,
            confidence_interval=(progression_rate * 0.9, min(1.0, progression_rate * 1.1)),
            sample_size=len(self.simulation_results),
            is_significant=progression_rate > 0.5,
            interpretation=f"Taux de progression: {prog_quality} ({progression_rate:.1%})",
            recommendation=prog_rec
        )
        
        # 2. Équilibre compétitif (distribution des Elos)
        all_elos = [user["final_elo"] for user in self.simulation_results]
        elo_range = max(all_elos) - min(all_elos)
        elo_mean = statistics.mean(all_elos)
        elo_std = statistics.stdev(all_elos) if len(all_elos) > 1 else 0
        
        # Coefficient de variation pour mesurer la dispersion relative
        cv_elo = elo_std / elo_mean if elo_mean != 0 else 0
        
        # Évaluation de l'équilibre
        if 0.05 <= cv_elo <= 0.15:
            balance_quality = "Optimal"
            balance_rec = "Équilibre parfait - Configuration idéale"
        elif 0.03 <= cv_elo <= 0.20:
            balance_quality = "Bon"
            balance_rec = "Équilibre satisfaisant - Surveillance continue"
        elif cv_elo < 0.03:
            balance_quality = "Trop concentré"
            balance_rec = "Augmenter différenciation - Ajuster facteur K"
        else:
            balance_quality = "Trop dispersé"
            balance_rec = "Réduire variance - Revoir paramètres"
        
        business_metrics["competitiveness_balance"] = MetricResult(
            name="competitiveness_balance", 
            value=elo_range,
            metric_type=MetricType.BUSINESS,
            confidence_interval=(elo_range * 0.8, elo_range * 1.2),
            sample_size=len(all_elos),
            is_significant=300 <= elo_range <= 800,
            interpretation=f"Équilibre: {balance_quality} (range: {elo_range:.0f}, CV: {cv_elo:.3f})",
            recommendation=balance_rec,
            effect_size=cv_elo
        )
        
        # 3. Engagement simulé (basé sur la consistance des performances)
        engagement_scores = []
        for user in self.simulation_results:
            attempt_details = user.get("attempt_details", [])
            if len(attempt_details) >= 10:
                # Mesurer la consistance dans les dernières tentatives
                recent_perfs = [a["performance"] for a in attempt_details[-10:]]
                consistency = 1 - (statistics.stdev(recent_perfs) / statistics.mean(recent_perfs))
                engagement_scores.append(max(0, consistency))
        
        if engagement_scores:
            avg_engagement = statistics.mean(engagement_scores)
            
            if avg_engagement > 0.7:
                eng_quality = "Élevé"
                eng_rec = "Engagement excellent - Système captivant"
            elif avg_engagement > 0.5:
                eng_quality = "Modéré"
                eng_rec = "Engagement correct - Améliorations possibles"
            else:
                eng_quality = "Faible"
                eng_rec = "Engagement insuffisant - Revoir mécaniques"
            
            business_metrics["user_engagement"] = MetricResult(
                name="user_engagement",
                value=avg_engagement,
                metric_type=MetricType.BUSINESS,
                confidence_interval=(min(engagement_scores), max(engagement_scores)),
                sample_size=len(engagement_scores),
                is_significant=avg_engagement > self.config.target_engagement_rate,
                interpretation=f"Engagement: {eng_quality} ({avg_engagement:.1%})",
                recommendation=eng_rec
            )
        
        logger.info(f"Métriques business calculées: {len(business_metrics)} métriques")
        return business_metrics
    
    def _calculate_distribution_metrics(self) -> Dict[str, MetricResult]:
        """Analyse des distributions clés du système"""
        logger.debug("Calcul métriques de distribution")
        dist_metrics = {}
        
        if not self.simulation_results:
            return dist_metrics
        
        # Distribution des Elos finaux
        final_elos = [user["final_elo"] for user in self.simulation_results]
        elo_dist = self.analyzer.stats_analyzer.distribution_analysis(final_elos, "final_elo")
        dist_metrics.update(elo_dist)
        
        # Distribution des changements Elo
        elo_changes = [user["elo_change"] for user in self.simulation_results]
        change_dist = self.analyzer.stats_analyzer.distribution_analysis(elo_changes, "elo_change")
        dist_metrics.update(change_dist)
        
        # Distribution des taux de succès
        success_rates = [user["success_rate"] for user in self.simulation_results]
        success_dist = self.analyzer.stats_analyzer.distribution_analysis(success_rates, "success_rate")
        dist_metrics.update(success_dist)
        
        logger.debug(f"Distributions analysées: {len(dist_metrics)} métriques")
        return dist_metrics
    
    def _generate_comprehensive_report(self) -> Dict:
        """Génère un rapport complet data-driven avec insights actionnables"""
        logger.info("Génération du rapport complet")
        
        duration = (self.execution_stats["end_time"] - self.execution_stats["start_time"]).total_seconds()
        
        report = {
            "meta": {
                "timestamp": datetime.now().isoformat(),
                "version": "3.0",
                "framework": "Advanced ELO Simulator",
                "config": asdict(self.config),
                "execution_stats": {
                    **self.execution_stats,
                    "duration_seconds": duration,
                    "users_per_second": self.execution_stats["total_users"] / duration if duration > 0 else 0
                }
            },
            "metrics": {name: asdict(metric) for name, metric in self.metrics.items()},
            "summary": self._generate_executive_summary(),
            "recommendations": self._generate_actionable_recommendations(),
            "quality_assessment": self._assess_system_quality(),
            "raw_data": self.simulation_results if self.config.save_detailed_results else None
        }
        
        # Sauvegarde du rapport
        if self.config.save_detailed_results:
            report_path = self.output_dir / "comprehensive_elo_analysis.json"
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False, default=str)
            
            # Rapport CSV pour analyse rapide
            self._save_csv_summary()
            
            logger.info(f"📄 Rapport complet sauvé: {report_path}")
        
        return report
    
    def _generate_executive_summary(self) -> Dict:
        """Génère un résumé exécutif avec insights clés pour décideurs"""
        logger.debug("Génération résumé exécutif")
        
        summary = {
            "system_health": "unknown",
            "overall_score": 0,
            "key_insights": [],
            "risk_factors": [],
            "strengths": [],
            "critical_actions": []
        }
        
        if not self.metrics:
            summary["key_insights"].append("Aucune métrique disponible pour l'évaluation")
            return summary
        
        # Calcul du score de santé global
        significant_metrics = [m for m in self.metrics.values() if m.is_significant]
        total_metrics = len(self.metrics)
        health_ratio = len(significant_metrics) / total_metrics if total_metrics > 0 else 0
        
        summary["overall_score"] = int(health_ratio * 100)
        
        # Classification de la santé système
        if health_ratio >= 0.85:
            summary["system_health"] = "excellent"
            summary["key_insights"].append("Système ELO de niveau production - Performance exceptionnelle")
        elif health_ratio >= 0.70:
            summary["system_health"] = "good"
            summary["key_insights"].append("Système ELO fonctionnel - Quelques optimisations recommandées")
        elif health_ratio >= 0.50:
            summary["system_health"] = "acceptable"
            summary["key_insights"].append("Système ELO acceptable - Améliorations nécessaires")
        else:
            summary["system_health"] = "needs_improvement"
            summary["key_insights"].append("Système ELO problématique - Refonte recommandée")
        
        # Analyse spécifique des métriques clés
        if "performance_elo_correlation" in self.metrics:
            corr_metric = self.metrics["performance_elo_correlation"]
            if corr_metric.value > 0.8:
                summary["strengths"].append(f"Excellente prédictivité (r={corr_metric.value:.3f})")
            elif corr_metric.value < 0.5:
                summary["risk_factors"].append(f"Corrélation performance-Elo insuffisante (r={corr_metric.value:.3f})")
                summary["critical_actions"].append("PRIORITÉ 1: Revoir algorithme de calcul Elo")
        
        if "profile_separation" in self.metrics:
            sep_metric = self.metrics["profile_separation"]
            if sep_metric.is_significant:
                summary["strengths"].append(f"Bonne différenciation des niveaux ({sep_metric.value:.0f} pts)")
            else:
                summary["risk_factors"].append("Différenciation insuffisante entre profils utilisateur")
                summary["critical_actions"].append("PRIORITÉ 2: Ajuster paramètres de différenciation")
        
        if "competitiveness_balance" in self.metrics:
            balance_metric = self.metrics["competitiveness_balance"]
            if balance_metric.is_significant:
                summary["strengths"].append("Équilibre compétitif approprié")
            else:
                summary["risk_factors"].append("Déséquilibre dans la distribution des ratings")
        
        if "user_engagement" in self.metrics:
            eng_metric = self.metrics["user_engagement"]
            if eng_metric.is_significant:
                summary["strengths"].append(f"Engagement utilisateur élevé ({eng_metric.value:.1%})")
            else:
                summary["risk_factors"].append("Engagement utilisateur insuffisant")
                summary["critical_actions"].append("PRIORITÉ 3: Améliorer mécaniques d'engagement")
        
        logger.info(f"Résumé exécutif: {summary['system_health']} ({summary['overall_score']}/100)")
        return summary
    
    def _generate_actionable_recommendations(self) -> List[Dict]:
        """Génère des recommandations concrètes et priorisées"""
        logger.debug("Génération recommandations actionnables")
        
        recommendations = []
        
        # Analyse des métriques pour générer recommandations
        if "performance_elo_correlation" in self.metrics:
            corr_metric = self.metrics["performance_elo_correlation"]
            if corr_metric.value < 0.6:
                recommendations.append({
                    "priority": "high",
                    "category": "algorithm",
                    "action": "Réviser le calcul de l'expected_score dans l'algorithme Elo",
                    "rationale": f"Corrélation trop faible: {corr_metric.value:.3f} < 0.6",
                    "expected_impact": "Amélioration prédictivité +20-40%",
                    "implementation_effort": "medium",
                    "timeline": "2-3 sprints"
                })
        
        if "profile_separation" in self.metrics:
            sep_metric = self.metrics["profile_separation"]
            if not sep_metric.is_significant:
                recommendations.append({
                    "priority": "high",
                    "category": "configuration",
                    "action": "Augmenter le facteur K pour améliorer la différenciation",
                    "rationale": f"Séparation insuffisante: {sep_metric.value:.0f} points",
                    "expected_impact": "Différenciation +50-100%",
                    "implementation_effort": "low",
                    "timeline": "1 sprint"
                })
        
        if "convergence_volatility" in self.metrics:
            conv_metric = self.metrics["convergence_volatility"]
            if not conv_metric.is_significant:
                recommendations.append({
                    "priority": "medium",
                    "category": "stability",
                    "action": "Réduire la volatilité en ajustant la courbe de facteur K",
                    "rationale": f"Système instable: volatilité {conv_metric.value:.1f}",
                    "expected_impact": "Stabilité +30-50%",
                    "implementation_effort": "medium",
                    "timeline": "1-2 sprints"
                })
        
        if "competitiveness_balance" in self.metrics:
            balance_metric = self.metrics["competitiveness_balance"]
            if balance_metric.effect_size and balance_metric.effect_size > 0.25:
                recommendations.append({
                    "priority": "low",
                    "category": "balance",
                    "action": "Ajuster les facteurs de difficulté pour un meilleur équilibre",
                    "rationale": "Distribution trop dispersée",
                    "expected_impact": "Équilibre +15-25%",
                    "implementation_effort": "low",
                    "timeline": "1 sprint"
                })
        
        # Recommandations générales basées sur la santé globale
        overall_health = self._assess_system_quality()
        if overall_health["score"] < 60:
            recommendations.append({
                "priority": "critical",
                "category": "architecture",
                "action": "Audit complet du système ELO avec experts",
                "rationale": f"Score global faible: {overall_health['score']}/100",
                "expected_impact": "Refonte système complète",
                "implementation_effort": "high",
                "timeline": "4-6 sprints"
            })
        
        # Tri par priorité
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        recommendations.sort(key=lambda x: priority_order.get(x["priority"], 4))
        
        logger.info(f"Recommandations générées: {len(recommendations)}")
        return recommendations
    
    def _assess_system_quality(self) -> Dict:
        """Évaluation quantitative de la qualité du système"""
        logger.debug("Évaluation qualité système")
        
        quality = {
            "score": 0,
            "dimensions": {
                "predictability": 0,
                "differentiation": 0,
                "stability": 0,
                "balance": 0,
                "engagement": 0
            },
            "grade": "F",
            "certification": "not_ready"
        }
        
        # Évaluation par dimensions (chaque dimension sur 20 points)
        total_score = 0
        
        # 1. Prédictivité (corrélation performance-Elo)
        if "performance_elo_correlation" in self.metrics:
            corr = abs(self.metrics["performance_elo_correlation"].value)
            if corr >= 0.9:
                quality["dimensions"]["predictability"] = 20
            elif corr >= 0.8:
                quality["dimensions"]["predictability"] = 18
            elif corr >= 0.7:
                quality["dimensions"]["predictability"] = 15
            elif corr >= 0.6:
                quality["dimensions"]["predictability"] = 12
            elif corr >= 0.5:
                quality["dimensions"]["predictability"] = 8
            else:
                quality["dimensions"]["predictability"] = 4
        
        # 2. Différenciation (séparation des profils)
        if "profile_separation" in self.metrics:
            if self.metrics["profile_separation"].is_significant:
                quality["dimensions"]["differentiation"] = 18
            else:
                quality["dimensions"]["differentiation"] = 8
        
        # 3. Stabilité (convergence)
        if "convergence_volatility" in self.metrics:
            if self.metrics["convergence_volatility"].is_significant:
                quality["dimensions"]["stability"] = 18
            else:
                quality["dimensions"]["stability"] = 10
        
        # 4. Équilibre (distribution)
        if "competitiveness_balance" in self.metrics:
            if self.metrics["competitiveness_balance"].is_significant:
                quality["dimensions"]["balance"] = 16
            else:
                quality["dimensions"]["balance"] = 8
        
        # 5. Engagement
        if "user_engagement" in self.metrics:
            if self.metrics["user_engagement"].is_significant:
                quality["dimensions"]["engagement"] = 16
            else:
                quality["dimensions"]["engagement"] = 8
        
        # Score total
        total_score = sum(quality["dimensions"].values())
        quality["score"] = total_score
        
        # Attribution du grade
        if total_score >= 85:
            quality["grade"] = "A+"
            quality["certification"] = "production_ready"
        elif total_score >= 80:
            quality["grade"] = "A"
            quality["certification"] = "production_ready"
        elif total_score >= 75:
            quality["grade"] = "B+"
            quality["certification"] = "staging_ready"
        elif total_score >= 70:
            quality["grade"] = "B"
            quality["certification"] = "staging_ready"
        elif total_score >= 60:
            quality["grade"] = "C+"
            quality["certification"] = "development_ready"
        elif total_score >= 50:
            quality["grade"] = "C"
            quality["certification"] = "development_ready"
        else:
            quality["grade"] = "F"
            quality["certification"] = "not_ready"
        
        logger.info(f"Qualité système: {quality['grade']} ({total_score}/100) - {quality['certification']}")
        return quality
    
    def _save_csv_summary(self):
        """Sauvegarde un résumé CSV pour analyse rapide"""
        csv_path = self.output_dir / "simulation_summary_advanced.csv"
        
        try:
            import csv
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'user_id', 'username', 'profile', 'category', 'difficulty', 'difficulty_factor',
                    'initial_elo', 'final_elo', 'elo_change', 'success_rate', 'total_xp', 
                    'total_attempts', 'final_performance'
                ])
                writer.writeheader()
                
                for result in self.simulation_results:
                    writer.writerow({
                        'user_id': result['user_id'],
                        'username': result['username'],
                        'profile': result['profile'],
                        'category': result['category'],
                        'difficulty': result['difficulty'],
                        'difficulty_factor': result['difficulty_factor'],
                        'initial_elo': result['initial_elo'],
                        'final_elo': round(result['final_elo'], 1),
                        'elo_change': round(result['elo_change'], 1),
                        'success_rate': round(result['success_rate'], 1),
                        'total_xp': round(result['total_xp'], 0),
                        'total_attempts': result['total_attempts'],
                        'final_performance': round(result['final_performance'], 1)
                    })
            
            logger.info(f"📊 Résumé CSV sauvé: {csv_path}")
        except Exception as e:
            logger.error(f"Erreur sauvegarde CSV: {e}")
    
    def print_detailed_report(self):
        """Affiche un rapport détaillé dans la console"""
        print("\n" + "="*80)
        print("🔬 RAPPORT AVANCÉ - ANALYSE SYSTÈME ELO")
        print("="*80)
        
        # Métadonnées
        duration = (self.execution_stats["end_time"] - self.execution_stats["start_time"]).total_seconds()
        print(f"\n📊 MÉTADONNÉES DE SIMULATION:")
        print(f"   • Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   • Durée: {duration:.1f}s")
        print(f"   • Utilisateurs simulés: {self.execution_stats['total_users']}")
        print(f"   • Tentatives totales: {self.execution_stats['total_attempts']}")
        print(f"   • Performance: {self.execution_stats['total_users']/duration:.1f} utilisateurs/sec")
        
        # Résumé exécutif
        summary = self._generate_executive_summary()
        quality = self._assess_system_quality()
        
        print(f"\n🎯 ÉVALUATION GLOBALE:")
        print(f"   • Santé système: {summary['system_health'].upper()}")
        print(f"   • Score qualité: {quality['score']}/100 (Grade: {quality['grade']})")
        print(f"   • Certification: {quality['certification'].replace('_', ' ').title()}")
        
        # Points forts et risques
        if summary["strengths"]:
            print(f"\n✅ POINTS FORTS:")
            for strength in summary["strengths"]:
                print(f"      • {strength}")
        
        if summary["risk_factors"]:
            print(f"\n⚠️  FACTEURS DE RISQUE:")
            for risk in summary["risk_factors"]:
                print(f"      • {risk}")
        
        # Métriques détaillées
        print(f"\n📈 MÉTRIQUES DÉTAILLÉES:")
        for name, metric in self.metrics.items():
            if metric.metric_type == MetricType.CORRELATION or metric.metric_type == MetricType.BUSINESS:
                status = "✅" if metric.is_significant else "❌"
                print(f"   {status} {name}: {metric.value:.3f}")
                print(f"      → {metric.interpretation}")
        
        # Actions critiques
        if summary["critical_actions"]:
            print(f"\n🚨 ACTIONS CRITIQUES:")
            for action in summary["critical_actions"]:
                print(f"      • {action}")
        
        # Recommandations
        recommendations = self._generate_actionable_recommendations()
        if recommendations:
            print(f"\n💡 RECOMMANDATIONS PRIORITAIRES:")
            for i, rec in enumerate(recommendations[:3], 1):
                print(f"   {i}. [{rec['priority'].upper()}] {rec['action']}")
                print(f"      → {rec['rationale']}")
                print(f"      → Impact: {rec['expected_impact']}")
        
        print(f"\n📁 Fichiers générés dans: {self.output_dir}")
        print("="*80)
    
    def print_analysis_tables(self):
        """Affiche des tableaux d'analyse détaillés comme dans domain_elo_simulation"""
        if not self.simulation_results:
            print("❌ Aucune donnée pour les tableaux d'analyse")
            return
        
        print("\n" + "="*80)
        print("📊 TABLEAUX D'ANALYSE DÉTAILLÉE")
        print("="*80)
        
        # 1. Statistiques globales
        self._print_global_stats_table()
        
        # 2. Analyse par profil
        self._print_profile_analysis_table()
        
        # 3. Analyse par difficulté
        self._print_difficulty_analysis_table()
        
        # 4. Corrélation et convergence
        self._print_correlation_convergence_table()
        
        print("="*80)
    
    def _print_global_stats_table(self):
        """Tableau des statistiques globales"""
        results = self.simulation_results
        
        total_users = len(results)
        final_elos = [r["final_elo"] for r in results]
        elo_changes = [r["elo_change"] for r in results]
        success_rates = [r["success_rate"] for r in results]
        
        avg_elo = statistics.mean(final_elos)
        median_elo = statistics.median(final_elos)
        std_elo = statistics.stdev(final_elos) if len(final_elos) > 1 else 0
        min_elo = min(final_elos)
        max_elo = max(final_elos)
        elo_range = max_elo - min_elo
        avg_change = statistics.mean(elo_changes)
        avg_success = statistics.mean(success_rates)
        
        print(f"\n📊 STATISTIQUES GLOBALES:")
        print(f"{'Métrique':<25} {'Valeur':<12} {'Interprétation'}")
        print("-" * 65)
        print(f"{'Utilisateurs':<25} {total_users:<12} {'Population simulée'}")
        print(f"{'Elo final moyen':<25} {avg_elo:<12.1f} {'Rating moyen atteint'}")
        print(f"{'Médiane Elo':<25} {median_elo:<12.1f} {'Valeur centrale'}")
        print(f"{'Écart-type Elo':<25} {std_elo:<12.1f} {'Variabilité système'}")
        print(f"{'Range Elo':<25} {elo_range:<12.1f} {'Écart min-max'}")
        print(f"{'Changement moyen':<25} {avg_change:<+12.1f} {'Progression moyenne'}")
        print(f"{'Réussite moyenne':<25} {avg_success:<12.1f}% {'Performance globale'}")
    
    def _print_profile_analysis_table(self):
        """Tableau d'analyse par profil utilisateur"""
        print(f"\n👥 ANALYSE PAR PROFIL D'UTILISATEUR:")
        print(f"{'Profil':<12} {'Nb':<4} {'Elo Final':<12} {'Δ Elo':<10} {'Réussite':<10} {'XP Total':<10} {'Stabilité'}")
        print("-" * 80)
        
        profile_data = {}
        
        # Regrouper par profil
        for profile_name in USER_PROFILES.keys():
            profile_results = [r for r in self.simulation_results if r["profile"] == profile_name]
            if not profile_results:
                continue
                
            final_elos = [r["final_elo"] for r in profile_results]
            elo_changes = [r["elo_change"] for r in profile_results]
            success_rates = [r["success_rate"] for r in profile_results]
            total_xps = [r["total_xp"] for r in profile_results]
            
            # Calculer la stabilité (inverse du coefficient de variation)
            avg_elo = statistics.mean(final_elos)
            std_elo = statistics.stdev(final_elos) if len(final_elos) > 1 else 0
            stability = (1 - (std_elo / avg_elo)) * 100 if avg_elo > 0 else 0
            
            profile_data[profile_name] = {
                'count': len(profile_results),
                'avg_elo': avg_elo,
                'avg_change': statistics.mean(elo_changes),
                'avg_success': statistics.mean(success_rates),
                'avg_xp': statistics.mean(total_xps),
                'stability': stability
            }
        
        # Trier par Elo décroissant
        sorted_profiles = sorted(profile_data.items(), key=lambda x: x[1]['avg_elo'], reverse=True)
        
        for profile_name, stats in sorted_profiles:
            stability_text = f"{stats['stability']:.1f}%"
            print(f"{profile_name:<12} {stats['count']:<4} {stats['avg_elo']:<12.1f} "
                  f"{stats['avg_change']:<+10.1f} {stats['avg_success']:<10.1f}% "
                  f"{stats['avg_xp']:<10.0f} {stability_text}")
        
        # Calcul des écarts entre profils adjacents
        print(f"\n📏 ÉCARTS ENTRE PROFILS ADJACENTS:")
        for i in range(len(sorted_profiles) - 1):
            current = sorted_profiles[i]
            next_profile = sorted_profiles[i + 1]
            gap = current[1]['avg_elo'] - next_profile[1]['avg_elo']
            status = "✅" if gap >= 50 else "⚠️" if gap >= 30 else "❌"
            print(f"   {status} {current[0]} → {next_profile[0]}: {gap:.0f} points")
    
    def _print_difficulty_analysis_table(self):
        """Tableau d'analyse par difficulté"""
        print(f"\n⚡ ANALYSE PAR NIVEAU DE DIFFICULTÉ:")
        print(f"{'Difficulté':<12} {'Factor':<8} {'Nb':<4} {'Elo Final':<12} {'Δ Elo':<10} {'Réussite':<10} {'Rating Théo':<12} {'Écart'}")
        print("-" * 90)
        
        # Créer les difficultés avec les données actuelles
        difficulties_data = []
        for diff_name, diff_config in DIFFICULTY_CONFIG.items():
            diff_results = [r for r in self.simulation_results if r["difficulty_factor"] == diff_config["xp_factor"]]
            if not diff_results:
                continue
            
            final_elos = [r["final_elo"] for r in diff_results]
            elo_changes = [r["elo_change"] for r in diff_results]
            success_rates = [r["success_rate"] for r in diff_results]
            
            expected_rating = 1500 + (diff_config["xp_factor"] - 1.0) * 200
            avg_elo = statistics.mean(final_elos)
            deviation = avg_elo - expected_rating
            
            difficulties_data.append({
                'name': diff_config["name"],
                'factor': diff_config["xp_factor"],
                'count': len(diff_results),
                'avg_elo': avg_elo,
                'avg_change': statistics.mean(elo_changes),
                'avg_success': statistics.mean(success_rates),
                'expected_rating': expected_rating,
                'deviation': deviation
            })
        
        # Trier par facteur de difficulté
        difficulties_data.sort(key=lambda x: x['factor'])
        
        for diff in difficulties_data:
            deviation_status = "✅" if abs(diff['deviation']) < 50 else "⚠️"
            print(f"{diff['name']:<12} {diff['factor']:<8.1f} {diff['count']:<4} "
                  f"{diff['avg_elo']:<12.1f} {diff['avg_change']:<+10.1f} "
                  f"{diff['avg_success']:<10.1f}% {diff['expected_rating']:<12.1f} "
                  f"{deviation_status} {diff['deviation']:+.0f}")
    
    def _print_correlation_convergence_table(self):
        """Tableau de corrélation et convergence"""
        print(f"\n🎯 MÉTRIQUES DE PERFORMANCE SYSTÈME:")
        print(f"{'Métrique':<30} {'Valeur':<12} {'Seuil':<12} {'Status':<8} {'Qualité'}")
        print("-" * 80)
        
        # Récupérer les métriques calculées
        if "performance_elo_correlation" in self.metrics:
            corr_metric = self.metrics["performance_elo_correlation"]
            corr_value = corr_metric.value
            corr_status = "✅" if corr_value >= 0.7 else "⚠️" if corr_value >= 0.5 else "❌"
            corr_quality = "Excellente" if corr_value >= 0.9 else "Forte" if corr_value >= 0.7 else "Modérée" if corr_value >= 0.5 else "Faible"
            print(f"{'Corrélation Performance-Elo':<30} {corr_value:<12.3f} {'≥0.700':<12} {corr_status:<8} {corr_quality}")
        
        if "profile_separation" in self.metrics:
            sep_metric = self.metrics["profile_separation"]
            sep_value = sep_metric.value
            sep_status = "✅" if sep_value >= 50 else "⚠️" if sep_value >= 30 else "❌"
            sep_quality = "Excellente" if sep_value >= 60 else "Bonne" if sep_value >= 50 else "Modérée" if sep_value >= 30 else "Insuffisante"
            print(f"{'Séparation Profils (pts)':<30} {sep_value:<12.1f} {'≥50.0':<12} {sep_status:<8} {sep_quality}")
        
        if "convergence_volatility" in self.metrics:
            vol_metric = self.metrics["convergence_volatility"]
            vol_value = vol_metric.value
            vol_status = "✅" if vol_value <= 20 else "⚠️" if vol_value <= 35 else "❌"
            vol_quality = "Excellente" if vol_value <= 10 else "Bonne" if vol_value <= 20 else "Modérée" if vol_value <= 35 else "Faible"
            print(f"{'Volatilité Convergence (pts)':<30} {vol_value:<12.1f} {'≤20.0':<12} {vol_status:<8} {vol_quality}")
        
        if "competitiveness_balance" in self.metrics:
            balance_metric = self.metrics["competitiveness_balance"]
            balance_value = balance_metric.value
            balance_status = "✅" if 250 <= balance_value <= 400 else "⚠️"
            balance_quality = "Optimal" if 300 <= balance_value <= 350 else "Bon" if 250 <= balance_value <= 400 else "Déséquilibré"
            print(f"{'Range Elo Global (pts)':<30} {balance_value:<12.1f} {'250-400':<12} {balance_status:<8} {balance_quality}")
        
        if "user_engagement" in self.metrics:
            eng_metric = self.metrics["user_engagement"]
            eng_value = eng_metric.value * 100  # Convertir en pourcentage
            eng_status = "✅" if eng_value >= 70 else "⚠️" if eng_value >= 50 else "❌"
            eng_quality = "Élevé" if eng_value >= 70 else "Modéré" if eng_value >= 50 else "Faible"
            print(f"{'Engagement Utilisateur (%)':<30} {eng_value:<12.1f} {'≥70.0':<12} {eng_status:<8} {eng_quality}")
        
        # Résumé de la santé globale
        quality = self._assess_system_quality()
        health_status = "✅" if quality["score"] >= 70 else "⚠️" if quality["score"] >= 50 else "❌"
        print(f"{'Score Global Système':<30} {quality['score']:<12.0f} {'≥70':<12} {health_status:<8} {quality['grade']}")
        
        print(f"\n🏆 CERTIFICATION: {quality['certification'].replace('_', ' ').title()}")

# =============================================================================
# CONFIGURATIONS PRÉDÉFINIES
# =============================================================================

PRESET_CONFIGS = {
    "minimal": SimulationConfig(
        users_per_profile=2,
        attempts_per_user=20,
        save_detailed_results=True,
        generate_graphs=False,
        output_dir="simulation_results",
        clean_before_run=True
    ),
    "standard": SimulationConfig(
        users_per_profile=5,
        attempts_per_user=50,
        save_detailed_results=True,
        generate_graphs=True,
        output_dir="simulation_results",
        clean_before_run=True
    ),
    "comprehensive": SimulationConfig(
        users_per_profile=8,
        attempts_per_user=100,
        save_detailed_results=True,
        generate_graphs=True,
        output_dir="simulation_results",
        clean_before_run=True
    ),
    "production": SimulationConfig(
        users_per_profile=15,
        attempts_per_user=200,
        confidence_level=0.99,
        save_detailed_results=True,
        generate_graphs=True,
        output_dir="simulation_results",
        clean_before_run=True
    )
}

# =============================================================================
# FONCTION PRINCIPALE
# =============================================================================

def main(config_name: str = "standard"):
    """
    Fonction principale du simulateur avancé
    
    Args:
        config_name: Nom de la configuration prédéfinie à utiliser
                   Valeurs spéciales:
                   - 'clean': Nettoie tous les résultats et termine
    """
    print("🔬 SIMULATEUR ELO AVANCÉ - DATA ENGINEERING FRAMEWORK")
    print("="*70)
    print("🏗️  Architecture production avec validation statistique rigoureuse")
    
    try:
        # Commande spéciale de nettoyage
        if config_name == "clean":
            print("\n🧹 MODE NETTOYAGE")
            AdvancedEloSimulator.clean_all_results()
            return 0
        
        # Sélection de la configuration
        if config_name in PRESET_CONFIGS:
            config = PRESET_CONFIGS[config_name]
            print(f"📋 Configuration '{config_name}' chargée")
        else:
            print(f"⚠️  Configuration '{config_name}' inconnue, utilisation de 'standard'")
            config = PRESET_CONFIGS["standard"]
        
        # Initialisation et exécution
        simulator = AdvancedEloSimulator(config)
        
        print(f"\n🚀 Démarrage simulation avec configuration {config_name}")
        print(f"   • {config.users_per_profile} utilisateurs × {len(USER_PROFILES)} profils")
        print(f"   • {config.attempts_per_user} tentatives par utilisateur")
        print(f"   • Niveau de confiance: {config.confidence_level*100:.0f}%")
        if config.clean_before_run:
            print("   • Nettoyage automatique activé")
        
        # Exécution de la simulation
        report = simulator.run_comprehensive_simulation()
        
        # Affichage du rapport avec tableaux
        simulator.print_detailed_report()
        simulator.print_analysis_tables()
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Erreur critique dans la simulation: {e}", exc_info=True)
        print(f"\n❌ ERREUR: {e}")
        return 1

if __name__ == "__main__":
    import sys
    
    # Support argument en ligne de commande
    config_name = sys.argv[1] if len(sys.argv) > 1 else "standard"
    exit_code = main(config_name)
    sys.exit(exit_code)