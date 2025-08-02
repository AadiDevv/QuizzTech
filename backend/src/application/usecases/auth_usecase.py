from typing import Optional
from application.interfaces.user_repository_interface import IUserRepository
from domain.entities.user import User
from domain.value_objects.email_validator import EmailValidator, create_email_validator
from infrastructure.auth.jwt_service import JWTService
from application.dtos.user_dtos import UserCreateDTO, UserLoginDTO


class AuthUseCase:
    """Use case pour l'authentification des utilisateurs avec JWT"""

    def __init__(
        self,
        user_repository: IUserRepository,
        jwt_service: JWTService,
        email_validation_level: str = "standard",
    ):
        self.user_repository = user_repository
        self.jwt_service = jwt_service
        self.email_validator = create_email_validator(email_validation_level)

    async def register_user(self, dto: UserCreateDTO) -> tuple[User, str]:
        """
        Règle métier : Inscription d'un nouvel utilisateur
        - Utilise la logique métier de l'entité User pour les validations
        - Hacher le mot de passe
        - Créer l'utilisateur
        - Générer un token JWT
        """
        # 1. Validation métier : Utiliser l'entité User pour valider
        if not User.validate_username(dto.username):
            raise ValueError(
                "Le nom d'utilisateur doit contenir au moins 3 caractères et être alphanumérique"
            )

        if not User.validate_password(dto.password):
            raise ValueError("Le mot de passe doit contenir au moins 6 caractères")

        # 2. Validation avancée de l'email
        email_result = self.email_validator.validate(dto.email)
        if not email_result.is_valid:
            error_message = "Email invalide : " + ", ".join(email_result.errors)
            raise ValueError(error_message)

        # Utiliser l'email normalisé
        normalized_email = email_result.normalized_email or dto.email

        # 3. Validation métier : Vérifier que l'email n'existe pas déjà
        existing_user_email = await self.user_repository.find_by_email(normalized_email)
        if existing_user_email:
            raise ValueError("Un utilisateur avec cet email existe déjà")

        # 4. Validation métier : Vérifier que le username n'existe pas déjà
        existing_user_username = await self.user_repository.find_by_username(
            dto.username
        )
        if existing_user_username:
            raise ValueError("Ce nom d'utilisateur est déjà pris")

        # 5. Hachage sécurisé du mot de passe avec JWT Service
        password_hash = self.jwt_service.hash_password(dto.password)

        # 6. Création de l'entité User (sans ID car sera généré par la DB)
        user_entity = User(
           id=0, username=dto.username, email=normalized_email, is_active=True
        )

        # 7. Vérification de la logique métier avant création
        if not user_entity.can_authenticate():
            raise ValueError("Données utilisateur invalides")

        # 8. Création en base via le repository
        created_user = await self.user_repository.create_user(
            user_entity, password_hash
        )

        # 9. Vérifier que l'utilisateur créé peut s'authentifier (logique métier)
        if not created_user.can_authenticate():
            raise ValueError("Impossible de créer l'utilisateur : données invalides")

        # 10. Génération du token JWT en utilisant la logique métier de l'entité
        token_data = created_user.to_jwt_payload()
        access_token = self.jwt_service.create_access_token(data=token_data)

        return created_user, access_token

    async def login_user(self, dto: UserLoginDTO) -> tuple[User, str]:
        """
        Règle métier : Connexion d'un utilisateur
        - Vérifier que l'utilisateur existe
        - Utiliser la logique métier de l'entité pour vérifier l'éligibilité
        - Vérifier le mot de passe
        - Générer un token JWT
        """
        # 1. Validation rapide de l'email (format seulement pour login)
        if not self.email_validator.validate_basic(dto.email):
            raise ValueError("Email ou mot de passe incorrect")

        # 2. Trouver l'utilisateur par email
        user = await self.user_repository.find_by_email(dto.email)
        if not user:
            raise ValueError("Email ou mot de passe incorrect")

        # 3. Vérifier que l'utilisateur peut s'authentifier (logique métier)
        if not user.can_authenticate():
            raise ValueError("Compte utilisateur désactivé ou invalide")

        # 4. Récupérer le hash du mot de passe depuis la base
        password_hash = await self.user_repository.get_password_hash(dto.email)
        if not password_hash:
            raise ValueError("Email ou mot de passe incorrect")

        # 5. Vérifier le mot de passe avec JWT Service
        if not self.jwt_service.verify_password(dto.password, password_hash):
            raise ValueError("Email ou mot de passe incorrect")

        # 6. Génération du token JWT en utilisant la logique métier de l'entité
        token_data = user.to_jwt_payload()
        access_token = self.jwt_service.create_access_token(data=token_data)

        return user, access_token

    def verify_token(self, token: str) -> Optional[dict]:
        """
        Vérifie un token JWT et retourne les informations utilisateur
        """
        return self.jwt_service.get_user_from_token(token)

    async def delete_user(self, user_id: str) -> dict:
        """
        Supprime un utilisateur par son ID
        """        
        # Supprimer l'utilisateur directement
        delete_result = await self.user_repository.delete_user(user_id)
        
        return {
            "success": delete_result.success,
            "message": delete_result.message,
            "deleted_count": delete_result.deleted_count
        }
    async def update_user(self, user  : User) -> dict:
        """
        Met à jour un utilisateur par son ID
        """
        return await self.user_repository.update_user(user)