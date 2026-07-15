# setup.py
"""
Script d'installation et de configuration automatique
Usage: python setup.py
"""

import os
import sys
import subprocess
from pathlib import Path
import secrets


def print_step(step, message):
    """Afficher une étape de configuration"""
    print(f"\n{'=' * 60}")
    print(f"ÉTAPE {step}: {message}")
    print('=' * 60)


def check_python_version():
    """Vérifier la version de Python"""
    print_step(1, "Vérification de Python")

    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9+ requis")
        print(f"   Version actuelle: {version.major}.{version.minor}")
        sys.exit(1)

    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")


def create_directories():
    """Créer la structure des dossiers"""
    print_step(2, "Création de la structure des dossiers")

    directories = [
        'config',
        'models',
        'api',
        'services',
        'database',
        'logs',
        'tests',
        'temp'
    ]

    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        # Créer __init__.py pour les packages Python
        if directory not in ['logs', 'temp']:
            (Path(directory) / '__init__.py').touch()

    print("✅ Dossiers créés")


def create_env_file():
    """Créer le fichier .env s'il n'existe pas"""
    print_step(3, "Configuration du fichier .env")

    env_file = Path('.env')

    if env_file.exists():
        print("⚠️  Le fichier .env existe déjà")
        response = input("   Voulez-vous le recréer ? (o/n): ")
        if response.lower() != 'o':
            print("✅ Fichier .env conservé")
            return

    # Générer une SECRET_KEY sécurisée
    secret_key = secrets.token_hex(32)

    env_content = f"""# Configuration de l'application Emotion Listening

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# Anthropic Claude API
ANTHROPIC_API_KEY=sk-ant-VOTRE_CLE_ICI
# ⚠️ Obtenez votre clé sur : https://console.anthropic.com/

# Database
DATABASE_URL=sqlite:///./emotion_app.db

# Redis
REDIS_URL=redis://localhost:6379/0

# Firebase
FIREBASE_CREDENTIALS_PATH=./config/firebase_config.json

# Whisper Model
WHISPER_MODEL_SIZE=base

# Emotion Analysis Model
EMOTION_MODEL=nlptown/bert-base-multilingual-uncased-sentiment

# Security (auto-généré)
SECRET_KEY={secret_key}

# Logging
LOG_LEVEL=INFO
"""

    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)

    print("✅ Fichier .env créé")
    print("⚠️  N'oubliez pas de configurer votre ANTHROPIC_API_KEY")


def create_gitignore():
    """Créer le fichier .gitignore"""
    print_step(4, "Création du .gitignore")

    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Configuration sensible
.env
config/firebase_config.json

# Base de données
*.db
*.sqlite

# Logs
logs/
*.log

# Fichiers temporaires
temp/
*.tmp

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
"""

    with open('.gitignore', 'w', encoding='utf-8') as f:
        f.write(gitignore_content)

    print("✅ .gitignore créé")


def check_redis():
    """Vérifier si Redis est disponible"""
    print_step(5, "Vérification de Redis")

    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis est accessible")
        return True
    except Exception as e:
        print("⚠️  Redis n'est pas accessible")
        print(f"   Erreur: {e}")
        print("\n   Pour installer Redis:")
        print("   - Windows: docker run -d -p 6379:6379 redis")
        print("   - Mac: brew install redis && brew services start redis")
        print("   - Linux: sudo apt-get install redis-server")
        return False


def initialize_database():
    """Initialiser la base de données"""
    print_step(6, "Initialisation de la base de données")

    try:
        from database.db import init_db
        init_db()
        print("✅ Base de données initialisée")
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")


def download_models():
    """Télécharger les modèles IA (optionnel)"""
    print_step(7, "Téléchargement des modèles IA")

    print("📥 Cette étape peut prendre plusieurs minutes...")
    response = input("   Voulez-vous télécharger les modèles maintenant ? (o/n): ")

    if response.lower() == 'o':
        try:
            print("\n   Téléchargement de Whisper base...")
            import whisper
            whisper.load_model("base")
            print("   ✅ Whisper téléchargé")

            print("\n   Téléchargement du modèle d'émotions...")
            from transformers import pipeline
            pipeline("text-classification", model="nlptown/bert-base-multilingual-uncased-sentiment")
            print("   ✅ Modèle d'émotions téléchargé")

            print("\n✅ Tous les modèles sont téléchargés")
        except Exception as e:
            print(f"⚠️  Erreur de téléchargement: {e}")
            print("   Les modèles seront téléchargés au premier usage")
    else:
        print("⚠️  Les modèles seront téléchargés au premier usage")


def create_readme():
    """Créer un README.md"""
    print_step(8, "Création de la documentation")

    readme_content = """# Application d'Écoute Émotionnelle

Application d'analyse émotionnelle avec IA qui analyse les textes et audios pour comprendre l'état émotionnel des utilisateurs et générer des réponses empathiques.

## 🚀 Démarrage Rapide

### 1. Configuration
```bash
# Activer l'environnement virtuel
source venv/bin/activate  # Mac/Linux
venv\\Scripts\\activate     # Windows

# Configurer les clés API dans .env
nano .env
```

### 2. Lancer l'application
```bash
# Démarrer Redis (si pas déjà lancé)
redis-server

# Démarrer le worker Celery
celery -A services.notification_service worker --loglevel=info

# Démarrer l'API
python main.py
```

### 3. Tester l'API
L'API sera disponible sur : http://localhost:8000

Documentation interactive : http://localhost:8000/docs

## 📋 Configuration Requise

- Python 3.9+
- Redis
- Clé API Anthropic Claude
- Firebase (pour notifications push)

## 📦 Technologies

- FastAPI
- Whisper (transcription audio)
- Transformers (analyse émotionnelle)
- Claude API (génération de réponses)
- Celery + Redis (tâches asynchrones)
- Firebase (notifications push)
"""

    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(readme_content)

    print("✅ README.md créé")


def final_checklist():
    """Afficher la checklist finale"""
    print("\n" + "=" * 60)
    print("🎉 INSTALLATION TERMINÉE")
    print("=" * 60)

    print("\n📋 CHECKLIST FINALE :\n")

    checklist = [
        ("✅", "Structure des dossiers créée"),
        ("✅", "Fichier .env créé"),
        ("⚠️", "Configurer ANTHROPIC_API_KEY dans .env"),
        ("⚠️", "Ajouter firebase_config.json dans config/"),
        ("❓", "Redis installé et lancé"),
        ("✅", "Base de données initialisée"),
    ]

    for status, item in checklist:
        print(f"  {status} {item}")

    print("\n" + "=" * 60)
    print("📚 PROCHAINES ÉTAPES :")
    print("=" * 60)
    print("""
1. Configurer votre clé API Anthropic :
   - Aller sur https://console.anthropic.com/
   - Copier votre clé API
   - Coller dans .env → ANTHROPIC_API_KEY

2. Configurer Firebase (optionnel pour notifications) :
   - Aller sur https://console.firebase.google.com/
   - Télécharger firebase_config.json
   - Placer dans config/

3. Lancer l'application :
   python main.py

4. Accéder à la documentation :
   http://localhost:8000/docs
""")


def main():
    """Fonction principale d'installation"""
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║     🎭 INSTALLATION - APPLICATION ÉCOUTE ÉMOTIONNELLE    ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

    try:
        check_python_version()
        create_directories()
        create_env_file()
        create_gitignore()
        check_redis()
        initialize_database()
        download_models()
        create_readme()
        final_checklist()

    except KeyboardInterrupt:
        print("\n\n⚠️  Installation interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erreur inattendue: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()