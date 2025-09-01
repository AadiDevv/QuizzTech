# domain/value_objects/quiz_constants.py
# Règles métier : catégories et difficultés valides dans notre domaine

QUIZ_CATEGORIES = [
    "SQL",
    "CMS",
    "Code",
    "DevOps",
]

QUIZ_TAGS = [
    "Apache Kafka",
    "Bash",
    "Cpanel",
    "Django",
    "Docker",
    "HTML",
    "JavaScript",
    "Kubernetes",
    "Laravel",
    "Linux",
    "MySQL",
    "Next.js",
    "nodeJS",
    "OpenShift",
    "PHP",
    "Postgres",
    "Python",
    "React",
    "Terraform",
    "Ubuntu",
    "VueJS",
    "WordPress",
]


QUIZ_DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Format fixe - règle métier de notre domaine
QUIZ_FORMAT = {
    "questions_per_quiz": 15,  # Format standard
    "api_max": 20,  # Limite de l'API externe
}
