# =============================================================================
# CONSTANTES QUIZ - Domain Value Objects
# =============================================================================

# region CONSTANTES SYNCHRONISÉES
# Dernière synchronisation: 2025-09-01 16:19:16
# Source: http://localhost:8000/types/categories

QUIZ_CATEGORIES = ["SQL", "CMS", "Code", "DevOps"]

QUIZ_TAGS = [
    "Django",
    "Bash",
    "HTML",
    "JavaScript",
    "Docker",
    "Next.js",
    "Apache Kafka",
    "Openshift",
    "Laravel",
    "Postgres",
    "Ubuntu",
    "nodeJS",
    "React",
    "Linux",
    "cPanel",
    "WordPress",
    "VueJS",
    "PHP",
    "Kubernetes",
    "Terraform",
    "MySQL",
    "Python",
]

# endregion

# region CONSTANTES DE DIFFICULTÉ
QUIZ_DIFFICULTIES = ["Easy", "Medium", "Hard"]

# endregion

# region FORMAT QUIZ
QUIZ_FORMAT = {
    "questions_per_quiz": 15,
    "time_limit_minutes": 30,
    "passing_score_percentage": 70,
}

# endregion
