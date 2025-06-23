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
    
    # Génération des tables
    await Tortoise.generate_schemas()
    print("✅ Tables créées!")
    
    await Tortoise.close_connections()
    print("🎯 Migration terminée!")

if __name__ == "__main__":
    asyncio.run(migrate())