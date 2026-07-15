# Application d'Écoute Émotionnelle

Application d'analyse émotionnelle avec IA qui analyse les textes et audios pour comprendre l'état émotionnel des utilisateurs et générer des réponses empathiques.

## 🚀 Démarrage Rapide

### 1. Configuration
```bash
# Activer l'environnement virtuel
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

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
