# config/constants.py
QUIZ_CATEGORIES = [
    "Linux", "BASH", "PHP", "Docker", "HTML", "Postgres", 
    "MySQL", "Laravel", "Kubernetes", "JavaScript", "Python", 
    "Openshift", "Terraform", "React", "Django", "cPanel", 
    "Ubuntu", "nodeJS", "WordPress", "Next.js", "VueJS", 
    "Apache Kafka"
]

QUIZ_DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Format fixe - simplicité avant tout !
QUIZ_FORMAT = {
    "questions_per_quiz": 15,  # Format standard
    "api_max": 20  # Limite de l'API externe
}