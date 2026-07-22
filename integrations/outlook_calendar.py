from O365 import Account
import logging

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    # Bloc de test déplacé 
    credentials = ('votre_client_id', 'votre_client_secret')
    account = Account(credentials)
    logger.info("Tentative d'authentification Outlook.")
    if account.authenticate(scopes=['basic', 'calendar']):
        logger.info("Authentification Outlook réussie.")
        schedule = account.schedule()
        events = schedule.get_events(include_recurring=True)
        for event in events:
            logger.info(f"Événement Outlook : {event.subject}, Début : {event.start}, Fin : {event.end}")
    else:
        logger.error("Échec de l'authentification Outlook.")
