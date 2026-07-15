import whisper
import tempfile
import os
from typing import Dict
from pathlib import Path


class AudioProcessor:
    """Traitement des fichiers audio"""

    def __init__(self, model_size: str = "base"):
        """
        Initialise le processeur audio

        Args:
            model_size: Taille du modèle Whisper (tiny, base, small, medium, large)
        """
        print(f"📥 Chargement du modèle Whisper {model_size}...")
        self.model = whisper.load_model(model_size)
        self.temp_dir = Path("temp")
        self.temp_dir.mkdir(exist_ok=True)
        print("✅ Modèle Whisper chargé")

    def transcribe_audio(self, audio_bytes: bytes, language: str = "fr") -> Dict:
        """
        Transcrit un fichier audio en texte

        Args:
            audio_bytes: Bytes du fichier audio
            language: Langue de l'audio (défaut: français)

        Returns:
            Dict contenant le texte transcrit et les métadonnées
        """
        # Créer un fichier temporaire
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav",
            dir=self.temp_dir
        )

        try:
            # Écrire les bytes audio
            temp_file.write(audio_bytes)
            temp_file.close()

            # Transcrire avec Whisper
            result = self.model.transcribe(
                temp_file.name,
                language=language,
                fp16=False  # Pour compatibilité CPU
            )

            return {
                "text": result["text"],
                "language": result.get("language", language),
                "segments": result.get("segments", [])
            }

        finally:
            # Nettoyer le fichier temporaire
            try:
                os.unlink(temp_file.name)
            except:
                pass

    def extract_audio_features(self, audio_bytes: bytes) -> Dict:
        """
        Extrait des caractéristiques audio (ton, volume, etc.)
        Pour analyse émotionnelle avancée

        Args:
            audio_bytes: Bytes du fichier audio

        Returns:
            Dict des caractéristiques audio
        """
        # Implémentation basique
        # Peut être étendu avec librosa pour analyse plus avancée

        return {
            "duration": 0,  # À calculer
            "sample_rate": 16000,
            "channels": 1
        }


# Instance globale
_audio_processor_instance = None


def get_audio_processor(model_size: str = "base") -> AudioProcessor:
    """Obtenir l'instance unique du processeur audio"""
    global _audio_processor_instance
    if _audio_processor_instance is None:
        _audio_processor_instance = AudioProcessor(model_size)
    return _audio_processor_instance