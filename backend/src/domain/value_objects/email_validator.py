"""
Value Object pour la validation d'email avancée
Architecture Clean - Domain Layer
"""
from dataclasses import dataclass
from typing import List, Optional
from email_validator import validate_email, EmailNotValidError
import dns.resolver
import dns.exception
import re


@dataclass(frozen=True)
class EmailValidationResult:
    """Résultat de la validation d'email"""
    is_valid: bool
    normalized_email: Optional[str]
    errors: List[str]
    warnings: List[str]
    
    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0
    
    @property
    def has_warnings(self) -> bool:
        return len(self.warnings) > 0


class EmailValidator:
    """
    Value Object pour la validation d'email
    Plusieurs niveaux de validation disponibles
    """
    
    # Domaines jetables les plus communs (fallback si lib pas disponible)
    COMMON_DISPOSABLE_DOMAINS = {
        '10minutemail.com', 'tempmail.org', 'guerrillamail.com', 
        'mailinator.com', '0-mail.com', 'throwaway.email'
    }
    
    def __init__(self, strict_mode: bool = False):
        """
        Args:
            strict_mode: Si True, applique toutes les validations avancées
        """
        self.strict_mode = strict_mode
    
    def validate(self, email: str) -> EmailValidationResult:
        """
        Validation complète d'un email
        
        Args:
            email: L'adresse email à valider
            
        Returns:
            EmailValidationResult avec tous les détails
        """
        errors = []
        warnings = []
        normalized_email = None
        
        # 1. Validation de base (format)
        try:
            validated_email = validate_email(email)
            normalized_email = validated_email.email
        except EmailNotValidError as e:
            errors.append(f"Format invalide: {str(e)}")
            return EmailValidationResult(False, None, errors, warnings)
        
        # 2. Validation anti-spam basique
        if self._is_suspicious_pattern(email):
            warnings.append("Pattern suspect détecté")
        
        # 3. Vérification domaine jetable
        if self._is_disposable_email(email):
            if self.strict_mode:
                errors.append("Adresses email jetables non autorisées")
            else:
                warnings.append("Adresse email jetable détectée")
        
        # 4. Vérification DNS (si mode strict)
        if self.strict_mode:
            domain = email.split('@')[1]
            if not self._domain_has_mx_record(domain):
                errors.append("Domaine sans serveur mail valide")
        
        is_valid = len(errors) == 0
        return EmailValidationResult(is_valid, normalized_email, errors, warnings)
    
    def validate_basic(self, email: str) -> bool:
        """Validation rapide - format seulement"""
        try:
            validate_email(email)
            return True
        except EmailNotValidError:
            return False
    
    def _is_disposable_email(self, email: str) -> bool:
        """Vérifie si c'est un email jetable"""
        domain = email.split('@')[1].lower()
        
        # Essai avec la bibliothèque
        try:
            from disposable_email_domains import blocklist
            return domain in blocklist
        except ImportError:
            # Fallback sur notre liste
            return domain in self.COMMON_DISPOSABLE_DOMAINS
    
    def _domain_has_mx_record(self, domain: str) -> bool:
        """Vérifie que le domaine a des enregistrements MX"""
        try:
            dns.resolver.resolve(domain, 'MX')
            return True
        except (dns.resolver.NXDOMAIN, dns.exception.DNSException):
            return False
    
    def _is_suspicious_pattern(self, email: str) -> bool:
        """Détecte des patterns suspects"""
        suspicious_patterns = [
            r'.*\d{4,}.*@',  # Trop de chiffres consécutifs
            r'.*[+]{2,}.*@',  # Trop de signes +
            r'.*\.{2,}.*@',   # Points consécutifs
        ]
        
        for pattern in suspicious_patterns:
            if re.match(pattern, email):
                return True
        return False


# Factory pour créer les validators
def create_email_validator(validation_level: str = "basic") -> EmailValidator:
    """
    Factory pour créer un EmailValidator
    
    Args:
        validation_level: "basic", "standard", "strict"
    """
    if validation_level == "strict":
        return EmailValidator(strict_mode=True)
    else:
        return EmailValidator(strict_mode=False) 