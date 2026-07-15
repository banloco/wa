from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config.settings import settings

# Créer l'engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

# Session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()


# ============================================
# MODÈLES DE DONNÉES
# ============================================

class User(Base):
    """Modèle Utilisateur"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)
    device_token = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Préférences
    notification_enabled = Column(Integer, default=1)  # 1=True, 0=False
    notification_start_hour = Column(Integer, default=9)
    notification_end_hour = Column(Integer, default=21)


class Entry(Base):
    """Modèle Entrée (journal émotionnel)"""
    __tablename__ = "entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    text = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Analyse émotionnelle
    mental_state = Column(String)
    sentiment = Column(String)
    valence = Column(Float)
    arousal = Column(Float)
    intensity = Column(Float)
    emotions = Column(JSON)  # Stockage JSON des émotions
    keywords = Column(JSON)  # Mots-clés détectés

    # Réponse générée
    generated_response = Column(Text)
    response_sent = Column(Integer, default=0)  # 1=envoyée, 0=non envoyée


class Notification(Base):
    """Modèle Notification"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    entry_id = Column(Integer, nullable=True)

    title = Column(String)
    body = Column(Text)
    sent_at = Column(DateTime, default=datetime.utcnow)
    success = Column(Integer, default=1)

    # Métadonnées
    mental_state = Column(String)
    notification_type = Column(String)  # immediate, scheduled, daily_check_in


# ============================================
# FONCTIONS UTILITAIRES
# ============================================

def get_db():
    """Obtenir une session de base de données"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialiser la base de données"""
    print("🗄️  Création des tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données initialisée")


def reset_db():
    """Réinitialiser la base de données (ATTENTION: supprime toutes les données)"""
    print("⚠️  Suppression de toutes les tables...")
    Base.metadata.drop_all(bind=engine)
    print("🗄️  Recréation des tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données réinitialisée")


if __name__ == "__main__":
    # Initialiser la base de données
    init_db()