import os

EXCLUDED_DIRS = {"__pycache__"}


def create_init_files(root_dir):
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Exclure les dossiers cachés et __pycache__
        dirnames[:] = [
            d for d in dirnames if not d.startswith(".") and d not in EXCLUDED_DIRS
        ]
        init_path = os.path.join(dirpath, "__init__.py")
        if not os.path.exists(init_path):
            with open(init_path, "w"):
                pass  # Crée un fichier vide


if __name__ == "__main__":
    create_init_files(os.path.dirname(os.path.abspath(__file__)))
