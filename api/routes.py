# api/routes.py
"""
Routes API pour l'application d'écoute émotionnelle
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from collections import Counter

from models.schemas import (
    TextInput,
    ResponseOutput,
    UserCreate,
    UserUpdate,
    UserResponse,
    EntryResponse,
    EntryDetailResponse,
    StatsResponse,
    HealthResponse
)
from database.db import get_db, User, Entry
from services.emotion_analyzer import get_analyzer
from services.audio_processor import get_audio_processor
from services.notification_service import get_notification_service
from config.settings import settings

# Créer le router
router = APIRouter()


# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def generate_suggestions(mental_state: str) -> List[str]:
    """Génère des suggestions basées sur l'état mental"""

    suggestions_map = {
        "Anxieux ou stressé": [
            "Pratiquer 5 minutes de respiration profonde",
            "Faire une courte promenade à l'extérieur",
            "Écouter de la musique apaisante",
            "Essayer la technique de relaxation musculaire progressive"
        ],
        "Mélancolique ou déprimé": [
            "Contacter un ami proche ou un membre de la famille",
            "Faire une activité créative (dessin, écriture, musique)",
            "Se rappeler 3 choses positives de la journée",
            "Prendre soin de soi (bain chaud, lecture agréable)"
        ],
        "Serein et positif": [
            "Profiter pleinement de ce moment de calme",
            "Partager cette énergie positive avec quelqu'un",
            "Planifier quelque chose qui vous fait plaisir",
            "Pratiquer la gratitude"
        ],
        "Énergique et enthousiaste": [
            "Canaliser cette énergie dans un projet qui vous passionne",
            "Faire de l'exercice physique",
            "Apprendre quelque chose de nouveau",
            "Partager votre enthousiasme avec d'autres"
        ],
        "Neutre et stable": [
            "Prendre un moment pour soi",
            "Faire le point sur ses objectifs",
            "Rester à l'écoute de ses besoins"
        ]
    }

    return suggestions_map.get(mental_state, [
        "Prendre soin de soi",
        "Rester à l'écoute de ses émotions"
    ])


def save_entry(db: Session, user_id: str, text: str, analysis: dict, response: str) -> int:
    """Sauvegarde une entrée dans la base de données"""

    entry = Entry(
        user_id=user_id,
        text=text,
        mental_state=analysis['mental_state'],
        sentiment=analysis['sentiment'],
        valence=analysis['valence'],
        arousal=analysis['arousal'],
        intensity=analysis['intensity'],
        emotions=analysis['emotions'],
        keywords=analysis['keywords'],
        generated_response=response,
        response_sent=0
    )

    db.add(entry)
    db.commit()
    db.refresh(entry)

    return entry.id


# ============================================
# ROUTES - ANALYSE
# ============================================

@router.post("/analyze/text", response_model=ResponseOutput, tags=["Analyse"])
async def analyze_text(
        input_data: TextInput,
        db: Session = Depends(get_db)
):
    """
    **Analyse un texte et génère une réponse empathique**

    Cette route permet d'analyser les émotions dans un texte et de recevoir
    une réponse personnalisée avec des suggestions d'actions.

    - **user_id**: Identifiant unique de l'utilisateur
    - **text**: Le texte à analyser (pensées, émotions, journal)
    """

    try:
        # Obtenir l'analyseur
        analyzer = get_analyzer()

        # Analyse émotionnelle
        print(f"📊 Analyse du texte pour {input_data.user_id}...")
        analysis = analyzer.analyze_emotions(input_data.text)

        # Génération de réponse empathique
        print(f"💭 Génération de la réponse...")
        response = analyzer.generate_empathic_response(input_data.text, analysis)

        # Suggestions
        suggestions = generate_suggestions(analysis['mental_state'])

        # Sauvegarder dans la base de données
        entry_id = save_entry(db, input_data.user_id, input_data.text, analysis, response)

        # Envoyer notification (si configuré)
        notification_service = get_notification_service()
        user = db.query(User).filter(User.user_id == input_data.user_id).first()

        if user and user.notification_enabled:
            template = notification_service.get_notification_template(analysis['mental_state'])
            notification_service.send_notification(
                user_id=input_data.user_id,
                device_token=user.device_token,
                title=template['title'],
                body=response,
                data={
                    'entry_id': str(entry_id),
                    'mental_state': analysis['mental_state']
                }
            )

        print(f"✅ Analyse terminée - État: {analysis['mental_state']}")

        return ResponseOutput(
            generated_message=response,
            emotion_analysis=analysis,
            suggestions=suggestions,
            entry_id=entry_id
        )

    except Exception as e:
        print(f"❌ Erreur: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur d'analyse: {str(e)}")


@router.post("/analyze/audio", response_model=ResponseOutput, tags=["Analyse"])
async def analyze_audio(
        audio: UploadFile = File(...),
        user_id: str = "anonymous",
        db: Session = Depends(get_db)
):
    """
    **Analyse un fichier audio, le transcrit et génère une réponse**

    Cette route permet d'envoyer un enregistrement vocal qui sera transcrit
    puis analysé émotionnellement.

    - **audio**: Fichier audio (formats supportés: WAV, MP3, M4A, etc.)
    - **user_id**: Identifiant de l'utilisateur
    """

    try:
        print(f"🎤 Réception audio de {user_id}...")

        # Lire le fichier audio
        audio_bytes = await audio.read()

        # Transcription avec Whisper
        print("🗣️  Transcription de l'audio...")
        audio_processor = get_audio_processor(settings.WHISPER_MODEL_SIZE)
        transcription = audio_processor.transcribe_audio(audio_bytes)
        text = transcription["text"]

        print(f"📝 Texte transcrit: {text[:100]}...")

        # Analyser le texte transcrit
        analyzer = get_analyzer()
        analysis = analyzer.analyze_emotions(text)
        response = analyzer.generate_empathic_response(text, analysis)
        suggestions = generate_suggestions(analysis['mental_state'])

        # Sauvegarder
        entry_id = save_entry(db, user_id, text, analysis, response)

        return ResponseOutput(
            generated_message=response,
            emotion_analysis=analysis,
            suggestions=suggestions,
            entry_id=entry_id
        )

    except Exception as e:
        print(f"❌ Erreur audio: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur traitement audio: {str(e)}")


# ============================================
# ROUTES - UTILISATEURS
# ============================================

@router.post("/user/create", response_model=UserResponse, tags=["Utilisateurs"])
async def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    **Créer un nouvel utilisateur**

    Enregistre un nouvel utilisateur dans le système avec ses préférences
    de notifications.
    """

    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(User.user_id == user_data.user_id).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Utilisateur existe déjà")

    user = User(
        user_id=user_data.user_id,
        device_token=user_data.device_token,
        notification_enabled=1 if user_data.notification_enabled else 0,
        notification_start_hour=user_data.notification_start_hour,
        notification_end_hour=user_data.notification_end_hour
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.get("/user/{user_id}", response_model=UserResponse, tags=["Utilisateurs"])
async def get_user(user_id: str, db: Session = Depends(get_db)):
    """**Récupérer les informations d'un utilisateur**"""

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    return user


@router.put("/user/{user_id}", response_model=UserResponse, tags=["Utilisateurs"])
async def update_user(
        user_id: str,
        user_update: UserUpdate,
        db: Session = Depends(get_db)
):
    """**Mettre à jour les informations d'un utilisateur**"""

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    # Mettre à jour les champs fournis
    if user_update.device_token is not None:
        user.device_token = user_update.device_token
    if user_update.notification_enabled is not None:
        user.notification_enabled = 1 if user_update.notification_enabled else 0
    if user_update.notification_start_hour is not None:
        user.notification_start_hour = user_update.notification_start_hour
    if user_update.notification_end_hour is not None:
        user.notification_end_hour = user_update.notification_end_hour

    db.commit()
    db.refresh(user)

    return user


# ============================================
# ROUTES - HISTORIQUE
# ============================================

@router.get("/user/{user_id}/history", response_model=List[EntryResponse], tags=["Historique"])
async def get_user_history(
        user_id: str,
        limit: int = 10,
        offset: int = 0,
        db: Session = Depends(get_db)
):
    """
    **Récupérer l'historique des entrées d'un utilisateur**

    - **limit**: Nombre maximum d'entrées à retourner (défaut: 10)
    - **offset**: Nombre d'entrées à sauter (pagination)
    """

    entries = db.query(Entry).filter(
        Entry.user_id == user_id
    ).order_by(Entry.timestamp.desc()).offset(offset).limit(limit).all()

    return entries


@router.get("/user/{user_id}/entry/{entry_id}", response_model=EntryDetailResponse, tags=["Historique"])
async def get_entry_detail(
        user_id: str,
        entry_id: int,
        db: Session = Depends(get_db)
):
    """**Récupérer les détails complets d'une entrée spécifique**"""

    entry = db.query(Entry).filter(
        Entry.id == entry_id,
        Entry.user_id == user_id
    ).first()

    if not entry:
        raise HTTPException(status_code=404, detail="Entrée non trouvée")

    return entry


# ============================================
# ROUTES - STATISTIQUES
# ============================================

@router.get("/user/{user_id}/stats", response_model=StatsResponse, tags=["Statistiques"])
async def get_user_stats(user_id: str, db: Session = Depends(get_db)):
    """
    **Obtenir les statistiques émotionnelles d'un utilisateur**

    Retourne des statistiques agrégées sur l'historique émotionnel :
    - Valence moyenne
    - Intensité moyenne
    - Distribution des états mentaux
    - Mots-clés les plus fréquents
    """

    entries = db.query(Entry).filter(Entry.user_id == user_id).all()

    if not entries:
        raise HTTPException(status_code=404, detail="Aucune donnée pour cet utilisateur")

    # Calculer les statistiques
    avg_valence = sum(e.valence for e in entries) / len(entries)
    avg_intensity = sum(e.intensity for e in entries) / len(entries)

    # Compter les états mentaux
    mental_states = {}
    for entry in entries:
        state = entry.mental_state
        mental_states[state] = mental_states.get(state, 0) + 1

    # Trouver les mots-clés les plus communs
    all_keywords = []
    for entry in entries:
        if entry.keywords:
            all_keywords.extend(entry.keywords)

    keyword_counts = Counter(all_keywords)
    most_common_keywords = [kw for kw, _ in keyword_counts.most_common(10)]

    return StatsResponse(
        user_id=user_id,
        total_entries=len(entries),
        average_valence=round(avg_valence, 2),
        average_intensity=round(avg_intensity, 2),
        mental_states_distribution=mental_states,
        first_entry=entries[-1].timestamp,
        last_entry=entries[0].timestamp,
        most_common_keywords=most_common_keywords
    )


# ============================================
# ROUTES - SYSTÈME
# ============================================

@router.get("/health", response_model=HealthResponse, tags=["Système"])
async def health_check():
    """**Vérification de l'état de santé de l'API**"""

    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        models={
            "emotion": "bert-multilingual (gratuit)",
            "sentiment": "xlm-roberta (gratuit)",
            "generation": "flan-t5-base (gratuit)",
            "whisper": settings.WHISPER_MODEL_SIZE
        }
    )