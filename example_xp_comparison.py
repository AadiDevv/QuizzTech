#!/usr/bin/env python3
"""
Exemple de comparaison entre l'ancien système XP (manuel) et le nouveau (automatique)

Ce script montre la différence entre les XP manuelles que vous avez saisies 
et les XP calculées automatiquement avec la nouvelle logique.
"""

from backend.src.domain.entities.user import UserQuizAttempt

# Simulation de vos données de test
test_cases = [
    {"name": "Cat1/Diff1 (Facile)", "correct": 12, "total": 15, "time": 45, "xp_factor": 1.0, "manual_xp": 60},
    {"name": "Cat2/Diff2 (Moyen)", "correct": 9, "total": 15, "time": 60, "xp_factor": 1.5, "manual_xp": 45},
    {"name": "Cat3/Diff3 (Difficile)", "correct": 14, "total": 15, "time": 40, "xp_factor": 2.0, "manual_xp": 70},
    {"name": "Cat1/Diff2 (Moyen)", "correct": 7, "total": 15, "time": 75, "xp_factor": 1.5, "manual_xp": 35},
    {"name": "Cat2/Diff1 (Facile)", "correct": 11, "total": 15, "time": 55, "xp_factor": 1.0, "manual_xp": 55},
    {"name": "Cat3/Diff2 (Moyen)", "correct": 13, "total": 15, "time": 38, "xp_factor": 1.5, "manual_xp": 65},
    {"name": "Cat1/Diff3 (Difficile)", "correct": 8, "total": 15, "time": 65, "xp_factor": 2.0, "manual_xp": 40},
    {"name": "Cat2/Diff3 (Difficile)", "correct": 10, "total": 15, "time": 58, "xp_factor": 2.0, "manual_xp": 50},
    {"name": "Cat3/Diff1 (Facile)", "correct": 13, "total": 15, "time": 42, "xp_factor": 1.0, "manual_xp": 65},
]

def compare_xp_systems():
    """Compare les deux systèmes XP"""
    print("=== COMPARAISON ANCIEN vs NOUVEAU SYSTÈME XP ===\n")
    print(f"{'Test':<25} {'Perf':<8} {'Manuel':<8} {'Auto(1.0/1.5/2.0)':<18} {'Auto(1.0/1.3/1.6)':<18} {'Diff':<8}")
    print("-" * 95)
    
    total_manual = 0
    total_auto_old = 0
    total_auto_new = 0
    
    for case in test_cases:
        # Performance
        success_rate = (case["correct"] / case["total"]) * 100
        
        # XP manuel (vos données)
        manual_xp = case["manual_xp"]
        
        # Auto XP avec anciens factors (1.0, 1.5, 2.0)
        auto_xp_old = UserQuizAttempt.calculate_xp_earned(
            correct_answers=case["correct"],
            total_questions=case["total"],
            time_taken_seconds=case["time"],
            difficulty_xp_factor=case["xp_factor"]
        )
        
        # Auto XP avec nouveaux factors recommandés (1.0, 1.3, 1.6)
        new_factor = case["xp_factor"]
        if case["xp_factor"] == 1.5:
            new_factor = 1.3
        elif case["xp_factor"] == 2.0:
            new_factor = 1.6
            
        auto_xp_new = UserQuizAttempt.calculate_xp_earned(
            correct_answers=case["correct"],
            total_questions=case["total"],
            time_taken_seconds=case["time"],
            difficulty_xp_factor=new_factor
        )
        
        # Différence
        diff = auto_xp_new - manual_xp
        diff_sign = "+" if diff > 0 else ""
        
        print(f"{case['name']:<25} {success_rate:>5.0f}% {manual_xp:>6} {auto_xp_old:>15} {auto_xp_new:>15} {diff_sign}{diff:>6}")
        
        total_manual += manual_xp
        total_auto_old += auto_xp_old
        total_auto_new += auto_xp_new
    
    print("-" * 95)
    print(f"{'TOTAUX':<25} {'':>8} {total_manual:>6} {total_auto_old:>15} {total_auto_new:>15} {total_auto_new - total_manual:>+6}")
    
    print(f"\n=== ANALYSE ===")
    print(f"🎯 XP Manuel total: {total_manual}")
    print(f"⚡ XP Auto (anciens factors): {total_auto_old}")
    print(f"✨ XP Auto (nouveaux factors): {total_auto_new}")
    print(f"\n📊 Le nouveau système:")
    print(f"   - Récompense mieux la performance")
    print(f"   - Équilibre mieux les difficultés")
    print(f"   - Encourage la progression naturelle")
    print(f"   - Évite le 'gaming' du système")

if __name__ == "__main__":
    compare_xp_systems()