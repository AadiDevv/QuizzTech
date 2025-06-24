import asyncio
import os
from dotenv import load_dotenv
from tortoise import Tortoise

load_dotenv()

async def migrate():
    """Migration simple et efficace"""
    print("🚀 Début migration...")
    
    await Tortoise.init(
        db_url=os.getenv("DB_URL"),
        modules={'models': ['src.infrastructure.models.tortoise_models']}
    )
    
    # Génération des tables (safe=True = ne supprime pas les tables existantes)
    await Tortoise.generate_schemas(safe=True)
    print("✅ Tables créées/mises à jour!")
    
    await Tortoise.close_connections()
    print("🎯 Migration terminée!")

async def reset_database():
    """Reset complet de la base (ATTENTION: supprime toutes les données!)"""
    print("⚠️  RESET COMPLET DE LA BASE...")
    
    await Tortoise.init(
        db_url=os.getenv("DB_URL"),
        modules={'models': ['src.infrastructure.models.tortoise_models']}
    )
    
    # Génération des tables
    await Tortoise.generate_schemas(safe=False) # safe=False = drop tables
    print("✅ Base réinitialisée!")
    
    await Tortoise.close_connections()
    print("🎯 Reset terminé!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--reset":
        asyncio.run(reset_database())
    else:
        asyncio.run(migrate())