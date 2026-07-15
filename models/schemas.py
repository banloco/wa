# models/schemas.py
"""
Schémas Pydantic pour la validation des données API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime


# ============================================
# SCHÉMAS D'ENTRÉE
# ============================================

class TextInput(BaseModel):
    """
    Schéma pour l'analyse de texte
    """
    user_id: str = Field(..., description="Identifiant unique de l'utilisateur")
    text: str = Field(..., min_length=1, description="Texte à analyser")
    timestamp: Optional[datetime] = Field(None, description="Horodatage de l'entrée")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "text": "Je me sens vraiment stressé aujourd'hui avec tout ce travail à faire"
            }
        }


class AudioInput(BaseModel):
    """
    Schéma pour les métadonnées audio
    """
    user_id: str = Field(..., description="Identifiant unique de l'utilisateur")
    duration: Optional[float] = Field(None, description="Durée en secondes")
    format: Optional[str] = Field(None, description="Format audio (wav, mp3, etc.)")


class UserCreate(BaseModel):
    """
    Schéma pour la création d'un utilisateur
    """
    user_id: str = Field(..., description="Identifiant unique de l'utilisateur")
    device_token: Optional[str] = Field(None, description="Token Firebase pour notifications")
    notification_enabled: bool = Field(True, description="Activer les notifications")
    notification_start_hour: int = Field(9, ge=0, le=23, description="Heure de début notifications")
    notification_end_hour: int = Field(21, ge=0, le=23, description="Heure de fin notifications")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "device_token": "firebase_token_here",
                "notification_enabled": True,
                "notification_start_hour": 9,
                "notification_end_hour": 21
            }
        }


class UserUpdate(BaseModel):
    """
    Schéma pour la mise à jour d'un utilisateur
    """
    device_token: Optional[str] = None
    notification_enabled: Optional[bool] = None
    notification_start_hour: Optional[int] = Field(None, ge=0, le=23)
    notification_end_hour: Optional[int] = Field(None, ge=0, le=23)


# ============================================
# SCHÉMAS DE SORTIE
# ============================================

class EmotionAnalysisResponse(BaseModel):
    """
    Schéma de réponse pour l'analyse émotionnelle
    """
    emotions: Dict[str, float] = Field(..., description="Scores des différentes émotions")
    sentiment: str = Field(..., description="Sentiment global (positive/negative/neutral)")
    valence: float = Field(..., ge=-1, le=1, description="Valence émotionnelle (-1 à +1)")
    arousal: float = Field(..., ge=0, le=1, description="Niveau d'activation (0 à 1)")
    intensity: float = Field(..., ge=0, le=1, description="Intensité émotionnelle (0 à 1)")
    keywords: List[str] = Field(..., description="Mots-clés émotionnels détectés")
    mental_state: str = Field(..., description="État mental général")

    class Config:
        json_schema_extra = {
            "example": {
                "emotions": {
                    "1 star": 0.15,
                    "2 stars": 0.20,
                    "3 stars": 0.30,
                    "4 stars": 0.25,
                    "5 stars": 0.10
                },
                "sentiment": "negative",
                "valence": -0.45,
                "arousal": 0.75,
                "intensity": 0.82,
                "keywords": ["stressé", "anxieux", "fatigué"],
                "mental_state": "Anxieux ou stressé"
            }
        }


class ResponseOutput(BaseModel):
    """
    Schéma de sortie complet avec réponse générée
    """
    generated_message: str = Field(..., description="Message empathique généré")
    emotion_analysis: EmotionAnalysisResponse = Field(..., description="Analyse émotionnelle")
    suggestions: List[str] = Field(..., description="Suggestions d'actions")
    entry_id: Optional[int] = Field(None, description="ID de l'entrée sauvegardée")

    class Config:
        json_schema_extra = {
            "example": {
                "generated_message": "Je comprends que vous traversez un moment stressant. Prenez une grande respiration.",
                "emotion_analysis": {
                    "mental_state": "Anxieux ou stressé",
                    "valence": -0.45,
                    "intensity": 0.82
                },
                "suggestions": [
                    "Pratiquer 5 minutes de respiration profonde",
                    "Faire une courte promenade"
                ],
                "entry_id": 42
            }
        }


class UserResponse(BaseModel):
    """
    Schéma de réponse utilisateur
    """
    id: int
    user_id: str
    device_token: Optional[str]
    notification_enabled: bool
    notification_start_hour: int
    notification_end_hour: int
    created_at: datetime

    class Config:
        from_attributes = True


class EntryResponse(BaseModel):
    """
    Schéma de réponse pour une entrée de journal
    """
    id: int
    user_id: str
    text: str
    mental_state: str
    valence: float
    intensity: float
    timestamp: datetime

    class Config:
        from_attributes = True


class EntryDetailResponse(BaseModel):
    """
    Schéma de réponse détaillée pour une entrée
    """
    id: int
    user_id: str
    text: str
    mental_state: str
    sentiment: str
    valence: float
    arousal: float
    intensity: float
    emotions: Dict
    keywords: List
    generated_response: str
    timestamp: datetime

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    """
    Schéma de réponse pour les statistiques utilisateur
    """
    user_id: str
    total_entries: int
    average_valence: float
    average_intensity: float
    mental_states_distribution: Dict[str, int]
    first_entry: datetime
    last_entry: datetime
    most_common_keywords: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "total_entries": 25,
                "average_valence": -0.15,
                "average_intensity": 0.68,
                "mental_states_distribution": {
                    "Anxieux ou stressé": 10,
                    "Serein et positif": 8,
                    "Neutre et stable": 7
                },
                "first_entry": "2024-01-01T10:00:00",
                "last_entry": "2024-12-21T15:30:00",
                "most_common_keywords": ["stressé", "content", "fatigué"]
            }
        }


class HealthResponse(BaseModel):
    """
    Schéma de réponse pour le health check
    """
    status: str
    timestamp: datetime
    models: Dict[str, str]


class ErrorResponse(BaseModel):
    """
    Schéma de réponse pour les erreurs
    """
    detail: str
    timestamp: datetime
    error_code: Optional[str] = None