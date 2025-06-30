#!/usr/bin/env python3
"""
Script temporaire pour lister les tables de la base Neon
"""
import asyncio
import os
from dotenv import load_dotenv
from tortoise import Tortoise

load_dotenv()

async def list_tables():
    """Liste toutes les tables de la base"""
    
    # Initialisation de la connexion
    await Tortoise.init(
        db_url=os.getenv("DB_URL"),
        modules={"models": ["src.infrastructure.models.tortoise_models"]}
    )
    
    # Récupérer la connexion
    connection = Tortoise.get_connection("default")
    
    # Requête pour lister les tables
    query = """
    SELECT table_name, table_type 
    FROM information_schema.tables 
    WHERE table_schema = 'public' 
    ORDER BY table_name;
    """
    
    result = await connection.execute_query(query)
    
    print("🗂️  TABLES DANS VOTRE BASE NEON:")
    print("=" * 40)
    
    for row in result[1]:  # result[1] contient les données
        table_name, table_type = row
        print(f"📋 {table_name} ({table_type})")
    
    print("=" * 40)
    print(f"✅ Total: {len(result[1])} tables trouvées")
    
    # Fermeture propre
    await Tortoise.close_connections()

if __name__ == "__main__":
    asyncio.run(list_tables()) 