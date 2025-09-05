"""
Tests de validation d'email
Intégré dans pytest avec fixtures
"""
import pytest
from unittest.mock import patch
from domain.value_objects.email_validator import create_email_validator


@pytest.mark.unit
class TestEmailValidation:
    """Tests de validation d'email avec différents niveaux"""

    @pytest.fixture
    def valid_emails(self):
        """Emails valides pour les tests (domaines réels)"""
        return [
            "user@gmail.com",
            "jean.dupont@yahoo.com", 
            "test+tag@outlook.com",
            "user.name@hotmail.com"
        ]

    @pytest.fixture
    def invalid_emails(self):
        """Emails invalides pour les tests"""
        return [
            "invalid-email",
            "user@",
            "@domain.com",
            "user..double@domain.com",
            "user@domain-without-mx-maybe.xyz"
        ]

    @pytest.fixture
    def suspicious_emails(self):
        """Emails suspects (jetables, etc.)"""
        return [
            "user@10minutemail.com",
            "test1234567@tempmail.org",
            "temp@guerrillamail.com"
        ]

    def test_basic_validation_accepts_valid_emails(self, valid_emails):
        """Test que la validation basique accepte les emails valides"""
        validator = create_email_validator("basic")
        
        for email in valid_emails:
            result = validator.validate(email)
            assert result.is_valid, f"Email valide rejeté: {email}"
            assert result.normalized_email == email

    def test_basic_validation_rejects_invalid_emails(self, invalid_emails):
        """Test que la validation basique rejette les emails invalides"""
        validator = create_email_validator("basic")
        
        for email in invalid_emails:
            result = validator.validate(email)
            assert not result.is_valid, f"Email invalide accepté: {email}"
            assert len(result.errors) > 0

    def test_standard_validation_warns_suspicious_emails(self, suspicious_emails):
        """Test que la validation standard avertit sur les emails suspects"""
        validator = create_email_validator("standard")
        
        for email in suspicious_emails:
            result = validator.validate(email)
            assert result.is_valid, f"Email suspect rejeté: {email}"
            assert len(result.warnings) > 0, f"Pas d'avertissement pour: {email}"

    def test_strict_validation_rejects_suspicious_emails(self, suspicious_emails):
        """Test que la validation stricte rejette les emails suspects"""
        validator = create_email_validator("strict")
        
        for email in suspicious_emails:
            result = validator.validate(email)
            # Seuls les domaines dans COMMON_DISPOSABLE_DOMAINS sont rejetés en mode strict
            if "10minutemail" in email or "guerrillamail" in email:
                assert not result.is_valid, f"Email jetable accepté en mode strict: {email}"
                assert len(result.errors) > 0
            else:
                # tempmail.org n'est pas dans la liste, donc accepté avec warning
                assert result.is_valid, f"Email non-jetable rejeté: {email}"
                assert len(result.warnings) > 0

    def test_email_normalization(self):
        """Test de normalisation des emails"""
        validator = create_email_validator("standard")
        
        # Test avec majuscules (normalisation automatique)
        result = validator.validate("USER@GMAIL.COM")
        assert result.is_valid
        assert result.normalized_email == "USER@gmail.com"  # email_validator ne normalise que le domaine
        
        # Test avec espaces (doit être rejeté)
        result = validator.validate("  user@gmail.com  ")
        assert not result.is_valid
        assert "SPACE" in result.errors[0]

    @pytest.mark.parametrize("level", ["basic", "standard", "strict"])
    def test_validation_levels_consistency(self, level, valid_emails):
        """Test que tous les niveaux acceptent les emails valides"""
        validator = create_email_validator(level)
        
        for email in valid_emails:
            result = validator.validate(email)
            assert result.is_valid, f"Email valide rejeté par {level}: {email}"

    def test_disposable_email_detection(self):
        """Test de détection des emails jetables"""
        validator = create_email_validator("standard")
        
        # Email jetable connu
        result = validator.validate("test@10minutemail.com")
        assert result.is_valid  # Accepté en mode standard
        assert len(result.warnings) > 0  # Mais avec avertissement
        
        # Email normal
        result = validator.validate("test@gmail.com")
        assert result.is_valid
        assert len(result.warnings) == 0

    def test_suspicious_pattern_detection(self):
        """Test de détection des patterns suspects"""
        validator = create_email_validator("standard")
        
        # Pattern suspect (trop de chiffres)
        result = validator.validate("test1234567@gmail.com")
        assert result.is_valid
        assert len(result.warnings) > 0
        assert "Pattern suspect" in result.warnings[0]
        
        # Email normal
        result = validator.validate("test@gmail.com")
        assert result.is_valid
        assert len(result.warnings) == 0
