import bcrypt
from typing import Optional
from application.interfaces.user_repository_interface import UserRepositoryInterface
from domain.entities.user import User

class AuthUseCase:
    """Use case pour l'authentification des utilisateurs"""
    
    def __init__(self, user_repository: UserRepositoryInterface):
        self.user_repository = user_repository
    
    async def register_user(self, username: str, email: str, password: str) -> User:
        """
        Règle métier : Inscription d'un nouvel utilisateur
        - Vérifier l'unicité de l'email et du username
        - Hacher le mot de passe
        - Créer l'utilisateur
        """
        # 1. Validation métier : Vérifier que l'email n'existe pas déjà
        existing_user_email = await self.user_repository.find_by_email(email)
        if existing_user_email:
            raise ValueError("Un utilisateur avec cet email existe déjà")
        
        # 2. Validation métier : Vérifier que le username n'existe pas déjà  
        existing_user_username = await self.user_repository.find_by_username(username)
        if existing_user_username:
            raise ValueError("Ce nom d'utilisateur est déjà pris")
        
        # 3. Validation métier : Vérifier la longueur du mot de passe
        if len(password) < 6:
            raise ValueError("Le mot de passe doit contenir au moins 6 caractères")
        
        # 4. Validation métier : Vérifier la longueur du username
        if len(username) < 3:
            raise ValueError("Le nom d'utilisateur doit contenir au moins 3 caractères")
        
        # 5. Hachage sécurisé du mot de passe
        password_hash = self._hash_password(password)
        
        # 6. Création de l'utilisateur
        user = await self.user_repository.create_user(
            username=username,
            email=email,
            password_hash=password_hash
        )
        
        return user
    
    async def login_user(self, email: str, password: str) -> User:
        """
        Règle métier : Connexion d'un utilisateur
        - Vérifier que l'utilisateur existe
        - Vérifier le mot de passe
        - Retourner l'utilisateur si authentifié
        """
        # 1. Trouver l'utilisateur par email
        user = await self.user_repository.find_by_email(email)
        if not user:
            raise ValueError("Email ou mot de passe incorrect")
        
        # 2. Récupérer le hash du mot de passe depuis la base
        password_hash = await self.user_repository.get_password_hash(email)
        if not password_hash:
            raise ValueError("Email ou mot de passe incorrect")
        
        # 3. Vérifier le mot de passe
        if not self._verify_password(password, password_hash):
            raise ValueError("Email ou mot de passe incorrect")
        
        return user
    
    def _hash_password(self, password: str) -> str:
        """Hache un mot de passe avec bcrypt"""
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        return password_hash.decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Vérifie un mot de passe contre son hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8')) 