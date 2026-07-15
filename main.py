# main.py
"""
Point d'entrée principal de l'application
Application d'Écoute Émotionnelle - VERSION GRATUITE
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime
import whisper
import io
import soundfile as sf
from sqlalchemy.orm import Session

# Imports locaux
from config.settings import settings, validate_configuration
from database.db import get_db, init_db, User, Entry
from services.emotion_analyzer import get_analyzer
from api.routes import router

# ============================================
# CONFIGURATION DE L'APPLICATION
# ============================================

app = FastAPI(
    title="🎭 Emotional Listening API",
    description="API d'analyse émotionnelle avec IA - 100% GRATUITE",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS (pour permettre les requêtes depuis le frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routes
app.include_router(router)


# ============================================
# INITIALISATION AU DÉMARRAGE
# ============================================

@app.on_event("startup")
async def startup_event():
    """Initialisation au démarrage de l'application"""
    print("\n" + "=" * 60)
    print("🚀 DÉMARRAGE DE L'APPLICATION")
    print("=" * 60)

    # Valider la configuration
    if not validate_configuration():
        print("⚠️  Vérifiez votre fichier .env")

    # Initialiser la base de données
    print("🗄️  Initialisation de la base de données...")
    init_db()

    # Pré-charger les modèles IA
    print("🤖 Chargement des modèles IA...")
    get_analyzer()  # Cela charge tous les modèles

    print("\n✅ Application prête !")
    print(f"📡 API disponible sur : http://{settings.API_HOST}:{settings.API_PORT}")
    print(f"📚 Documentation : http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print("=" * 60 + "\n")


# ============================================
# LANCEMENT DE L'APPLICATION
# ============================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )