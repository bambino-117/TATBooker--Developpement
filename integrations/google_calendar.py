import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
import logging
import socket

logger = logging.getLogger(__name__)

# Configuration de l'API Google Calendar 
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

# Timeout global pour les sockets (évite le blocage lors de build())
socket.setdefaulttimeout(10)

# Résolution du chemin absolu pour les credentials (Obj 54/55)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE_ACCOUNT_FILE = os.path.join(BASE_DIR, 'service_account.json')

def get_calendar_events(calendar_id, time_min, time_max):
    """Récupère les événements depuis Google Calendar avec gestion d'erreurs."""
    try:
        if not os.path.exists(SERVICE_ACCOUNT_FILE):
            logger.error(f"[GOOGLE_CAL] Fichier de credentials introuvable : {SERVICE_ACCOUNT_FILE}")
            return []

        logger.info(f"[GOOGLE_CAL] Récupération pour {calendar_id} ({time_min} -> {time_max})")
        credentials = service_account.Credentials.from_service_account_file(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        # Utilisation de static_discovery=False pour éviter un appel HTTP supplémentaire au démarrage
        service = build('calendar', 'v3', credentials=credentials, static_discovery=False)

        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime'
        ).execute(num_retries=2)
        events = events_result.get('items', [])
        logger.info(f"[GOOGLE_CAL] {len(events)} événements récupérés.")
        return events
    except Exception as e:
        logger.error(f"[GOOGLE_CAL] Erreur lors de la récupération : {e}")
        return []

if __name__ == "__main__":
    logger.info("Module google_calendar chargé en mode direct.")
