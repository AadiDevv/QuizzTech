import asyncio
import os
import sys
from dotenv import load_dotenv
from tortoise import Tortoise

load_dotenv()

# Ajout du chemin src au PYTHONPATH pour l'exécution locale
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)


async def migrate():
    """Migration simple et efficace avec gestion d'erreurs"""
    print("🚀 Début migration...")
    
    try:
        db_url = os.getenv("DB_URL")
        if not db_url:
            print("❌ Variable DB_URL non définie!")
            return
            
        print(f"📊 Connexion à la base de données...")
        
        await Tortoise.init(
            db_url=db_url,
            modules={"models": ["infrastructure.models.tortoise_models"]},
        )

        # Génération des tables (safe=True = ne supprime pas les tables existantes)
        await Tortoise.generate_schemas(safe=True)
        print("✅ Tables créées/mises à jour!")

        await Tortoise.close_connections()
        print("🎯 Migration terminée!")
        
    except Exception as e:
        print(f"❌ Erreur lors de la migration: {str(e)}")
        raise


async def reset_database():
    """Reset complet de la base (ATTENTION: supprime toutes les données!)"""
    print("⚠️  RESET COMPLET DE LA BASE...")

    await Tortoise.init(
        db_url=os.getenv("DB_URL"),
        modules={"models": ["infrastructure.models.tortoise_models"]},
    )

    # Génération des tables
    await Tortoise.generate_schemas(safe=False)  # safe=False = drop tables
    print("✅ Base réinitialisée!")

    await Tortoise.close_connections()
    print("🎯 Reset terminé!")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        asyncio.run(reset_database())
    else:
        asyncio.run(migrate())
