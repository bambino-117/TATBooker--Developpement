import logging
import smtplib
import ssl
from email.message import EmailMessage
from typing import Any

logger = logging.getLogger(__name__)

class NotificationService:
    """
    Gère l'envoi de notifications, notamment par email.
    Objectif 65.
    """

    def __init__(self, service_locator: Any):
        self.service_locator = service_locator
        self.settings_service = self.service_locator.get('settings_service')

    def send_notification_email(self, subject: str, body: str) -> bool:
        """
        Envoie un email de notification en utilisant les paramètres SMTP de l'application.
        """
        # Récupération des paramètres SMTP
        is_enabled = self.settings_service.get_setting("Email", "smtp_enabled", "False") == "True"
        if not is_enabled:
            logger.info("[EMAIL] Envoi d'email désactivé dans les paramètres. Notification ignorée.")
            return False

        smtp_host = self.settings_service.get_setting("Email", "smtp_host")
        smtp_port = int(self.settings_service.get_setting("Email", "smtp_port", 587))
        smtp_user = self.settings_service.get_setting("Email", "smtp_user")
        smtp_pass = self.settings_service.get_setting("Email", "smtp_password")
        recipient_email = self.settings_service.get_setting("Email", "notification_recipient")

        if not all([smtp_host, smtp_user, smtp_pass, recipient_email]):
            logger.error("[EMAIL] Configuration SMTP incomplète. Impossible d'envoyer l'email.")
            return False

        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = smtp_user
        msg['To'] = recipient_email

        logger.info(f"[EMAIL] Tentative d'envoi de l'email de notification à {recipient_email}")

        try:
            # Utilisation de SSL pour la sécurité
            context = ssl.create_default_context()
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls(context=context)
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            
            logger.info(f"[EMAIL] Email de notification envoyé avec succès à {recipient_email}.")
            return True
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"[EMAIL] Erreur d'authentification SMTP: {e}. Vérifiez les identifiants.", exc_info=True)
        except Exception as e:
            logger.error(f"[EMAIL] Erreur lors de l'envoi de l'email: {e}", exc_info=True)
        
        return False