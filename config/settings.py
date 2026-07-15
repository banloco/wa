from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Configuration de l'application"""

    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True

    # Anthropic API
    ANTHROPIC_API_KEY: str

    # Database
    DATABASE_URL: str = "sqlite:///./emotion_app.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Firebase
    FIREBASE_CREDENTIALS_PATH: str = "./config/firebase_config.json"

    # Models
    WHISPER_MODEL_SIZE: str = "base"
    EMOTION_MODEL: str = "nlptown/bert-base-multilingual-uncased-sentiment"

    # Security
    SECRET_KEY: str

    # Logging
    LOG_LEVEL: str = "INFO"

    # Directories
    BASE_DIR: Path = Path(__file__).parent.parent
    LOGS_DIR: Path = BASE_DIR / "logs"

    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Créer les dossiers nécessaires
        self.LOGS_DIR.mkdir(exist_ok=True)


# Instance globale
settings = Settings()


# Vérifications au démarrage
def validate_configuration():
    """Valide que toutes les configurations nécessaires sont présentes"""

    errors = []

    # Vérifier la clé Anthropic
    if not settings.ANTHROPIC_API_KEY or settings.ANTHROPIC_API_KEY == "votre_cle_api_anthropic_ici":
        errors.append("❌ ANTHROPIC_API_KEY non configurée dans .env")

    # Vérifier Firebase
    if not os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
        errors.append(f"❌ Fichier Firebase non trouvé : {settings.FIREBASE_CREDENTIALS_PATH}")

    # Vérifier SECRET_KEY
    if not settings.SECRET_KEY or settings.SECRET_KEY == "votre_secret_key_ici_generer_avec_openssl":
        errors.append("❌ SECRET_KEY non configurée dans .env")

    if errors:
        print("\n🚨 ERREURS DE CONFIGURATION :")
        for error in errors:
            print(f"  {error}")
        print("\n📝 Veuillez vérifier votre fichier .env\n")
        return False

    print("✅ Configuration validée avec succès")
    return True


if __name__ == "__main__":
    # Test de la configuration
    validate_configuration()