#!/usr/bin/env python3
"""
Script de test pour la validation d'email avancée
Test des différents niveaux de validation
"""
import asyncio
from src.domain.value_objects.email_validator import create_email_validator

def test_email_validation():
    """Test des différents niveaux de validation d'email"""
    
    # Emails de test
    test_emails = [
        # ✅ Emails valides
        "user@example.com",
        "jean.dupont@gmail.com", 
        "test+tag@domain.org",
        
        # ⚠️ Emails avec warnings
        "user@10minutemail.com",  # Email jetable
        "test1234567@tempmail.org",  # Jetable + pattern suspect
        
        # ❌ Emails invalides
        "invalid-email",
        "user@",
        "@domain.com",
        "user..double@domain.com",
        "user@domain-without-mx-maybe.xyz"  # Domaine potentiellement sans MX
    ]
    
    print("🧪 TEST DE VALIDATION D'EMAIL")
    print("=" * 60)
    
    # Test des différents niveaux
    for level in ["basic", "standard", "strict"]:
        print(f"\n📋 NIVEAU : {level.upper()}")
        print("-" * 40)
        
        validator = create_email_validator(level)
        
        for email in test_emails:
            result = validator.validate(email)
            
            # Statut
            status = "✅" if result.is_valid else "❌"
            print(f"{status} {email}")
            
            # Erreurs
            if result.errors:
                print(f"   🚫 Erreurs: {', '.join(result.errors)}")
            
            # Warnings  
            if result.warnings:
                print(f"   ⚠️  Warnings: {', '.join(result.warnings)}")
            
            # Email normalisé
            if result.normalized_email and result.normalized_email != email:
                print(f"   📧 Normalisé: {result.normalized_email}")
            
            print()
    
    print("=" * 60)
    print("📊 NIVEAUX DE VALIDATION:")
    print("  • BASIC    : Format seulement")
    print("  • STANDARD : Format + anti-jetable (warnings)")  
    print("  • STRICT   : Format + anti-jetable + DNS (erreurs)")

if __name__ == "__main__":
    test_email_validation() 