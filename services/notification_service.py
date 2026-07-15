from datetime import datetime
from typing import Dict, Optional
import json
from pathlib import Path


class NotificationService:
    """Service de gestion des notifications"""

    def __init__(self, firebase_enabled: bool = False):
        self.firebase_enabled = firebase_enabled
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)

        if firebase_enabled:
            try:
                import firebase_admin
                from firebase_admin import credentials

                # Initialiser Firebase si configuré
                cred = credentials.Certificate("config/firebase_config.json")
                firebase_admin.initialize_app(cred)
                print("✅ Firebase initialisé")
            except Exception as e:
                print(f"⚠️  Firebase non disponible: {e}")
                self.firebase_enabled = False

    def send_notification(
            self,
            user_id: str,
            device_token: Optional[str],
            title: str,
            body: str,
            data: Dict = None
    ) -> bool:
        """
        Envoie une notification à l'utilisateur

        Args:
            user_id: ID de l'utilisateur
            device_token: Token Firebase de l'appareil
            title: Titre de la notification
            body: Corps du message
            data: Données supplémentaires

        Returns:
            bool: True si envoyé avec succès
        """

        notification_data = {
            "user_id": user_id,
            "title": title,
            "body": body,
            "data": data or {},
            "timestamp": datetime.now().isoformat(),
            "sent": False
        }

        # Si Firebase est activé et token disponible
        if self.firebase_enabled and device_token:
            try:
                from firebase_admin import messaging

                message = messaging.Message(
                    notification=messaging.Notification(
                        title=title,
                        body=body
                    ),
                    data=data or {},
                    token=device_token
                )

                response = messaging.send(message)
                notification_data["sent"] = True
                notification_data["firebase_response"] = response

                print(f"✅ Notification envoyée à {user_id}")

            except Exception as e:
                print(f"❌ Erreur envoi Firebase: {e}")
                notification_data["error"] = str(e)

        else:
            # Mode simulation (pour développement sans Firebase)
            print(f"📬 [SIMULATION] Notification pour {user_id}:")
            print(f"   📧 {title}")
            print(f"   💬 {body}")
            notification_data["sent"] = True
            notification_data["mode"] = "simulation"

        # Logger la notification
        self._log_notification(notification_data)

        return notification_data["sent"]

    def _log_notification(self, notification_data: Dict):
        """Enregistre la notification dans les logs"""

        log_file = self.logs_dir / "notifications.jsonl"

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(notification_data, ensure_ascii=False) + '\n')

    def get_notification_template(self, mental_state: str) -> Dict[str, str]:
        """
        Retourne un template de notification selon l'état mental

        Args:
            mental_state: État mental de l'utilisateur

        Returns:
            Dict avec title et emoji
        """

        templates = {
            "Anxieux ou stressé": {
                "title": "💙 Prenez un moment pour vous",
                "emoji": "🧘",
                "color": "#4A90E2"
            },
            "Mélancolique ou déprimé": {
                "title": "🌟 Vous n'êtes pas seul(e)",
                "emoji": "💛",
                "color": "#F5A623"
            },
            "Serein et positif": {
                "title": "✨ Continuez sur cette voie",
                "emoji": "😊",
                "color": "#7ED321"
            },
            "Énergique et enthousiaste": {
                "title": "🚀 Quelle énergie !",
                "emoji": "⚡",
                "color": "#F8E71C"
            },
            "Neutre et stable": {
                "title": "🌿 Moment de réflexion",
                "emoji": "🍃",
                "color": "#50E3C2"
            }
        }

        return templates.get(mental_state, {
            "title": "💭 Votre message d'aujourd'hui",
            "emoji": "💚",
            "color": "#4A4A4A"
        })


# Instance globale
_notification_service_instance = None


def get_notification_service(firebase_enabled: bool = False) -> NotificationService:
    """Obtenir l'instance unique du service de notifications"""
    global _notification_service_instance
    if _notification_service_instance is None:
        _notification_service_instance = NotificationService(firebase_enabled)
    return _notification_service_instance