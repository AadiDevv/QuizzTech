from tortoise import Tortoise
import os
from dotenv import load_dotenv

load_dotenv()


async def init_db():
    """Init DB - Simple mais propre"""

    await Tortoise.init(
        db_url=os.getenv("DB_URL"),
        modules={"models": ["infrastructure.models.tortoise_models"]},
    )
    await Tortoise.generate_schemas()


async def close_db():
    """Fermeture propre"""
    await Tortoise.close_connections()


# Configuration pour Aerich
TORTOISE_ORM = {
    "connections": {"default": os.getenv("DB_URL", "sqlite://db.sqlite3")},
    "apps": {
        "models": {
            "models": ["src.infrastructure.models.tortoise_models", "aerich.models"],
            "default_connection": "default",
        },
    },
}
