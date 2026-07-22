import logging
from datetime import datetime, date
from typing import Optional

logger = logging.getLogger(__name__)

class ContractService:
    """
    Service gérant la logique du cycle de vie des contrats (Objectif 46).
    Détermine le statut dynamique basé sur les dates de validité. 
    """
    STATUS_ACTIVE = "Actif"
    STATUS_RENEWAL = "Alerte Renewal"
    STATUS_EXPIRED = "Échu"
    STATUS_FUTURE = "Futur"
    STATUS_UNKNOWN = "Non défini"

    def __init__(self) -> None:
        print("[DEBUG] contract_service: Initialisation du service de gestion des contrats.")

    @staticmethod
    def get_status(start_date_str: Optional[str], end_date_str: Optional[str]) -> str:
        """
        Calcule le statut du contrat à l'instant T.
        Alerte déclenchée si la fin de contrat est dans moins de 30 jours.
        """
        print(f"[DEBUG] contract_service: Vérification du statut ({start_date_str} -> {end_date_str}).")
        logger.info(f"Analyse statut contrat : {start_date_str} -> {end_date_str}")

        if not start_date_str or not end_date_str:
            print("[DEBUG] contract_service: Dates manquantes, statut inconnu.")
            logger.debug("Dates de contrat manquantes, statut inconnu.")
            return ContractService.STATUS_UNKNOWN

        try:
            today = date.today()
            start_date = ContractService._parse_date(start_date_str)
            end_date = ContractService._parse_date(end_date_str)

            if not start_date or not end_date:
                print("[ERROR] contract_service: Erreur de format de date détectée.")
                logger.warning(f"Erreur de format de date pour contrat : Start='{start_date_str}', End='{end_date_str}'")
                return "Erreur Format"

            if today < start_date:
                print(f"[DEBUG] contract_service: Contrat futur (Démarrage: {start_date}).")
                logger.info(f"Contrat futur : Démarre le {start_date}")
                return ContractService.STATUS_FUTURE
            
            if today > end_date:
                print(f"[DEBUG] contract_service: Contrat expiré le {end_date}.")
                logger.warning(f"Contrat échu : Expiré le {end_date}")
                return ContractService.STATUS_EXPIRED

            days_remaining = (end_date - today).days
            if 0 <= days_remaining <= 30:
                print(f"[DEBUG] contract_service: Alerte Renewal ({days_remaining}j restants).")
                logger.warning(f"Alerte Renewal : Contrat expire dans {days_remaining} jours ({end_date})")
                return ContractService.STATUS_RENEWAL

            status = ContractService.STATUS_ACTIVE
            print(f"[DEBUG] contract_service: Contrat actif ({days_remaining} jours restants).")
            logger.info(f"Contrat actif : {days_remaining} jours restants.")
            return status
        except Exception as e:
            print(f"[ERROR] contract_service: Échec critique du calcul de statut : {e}")
            logger.error(f"Erreur lors du calcul du statut contrat : {e}")
            return "Erreur Calcul"

    @staticmethod
    def _parse_date(date_str: str) -> Optional[date]:
        """Parseur robuste supportant les formats standards du projet."""
        print(f"[DEBUG] contract_service: Tentative de parsing de la date '{date_str}'.")
        logger.debug(f"Tentative de parsing de date : '{date_str}'")
        
        # Nettoyage pour supporter les timestamps ISO (ex: 2026-05-27T10:00:00)
        clean_date = str(date_str).split('T')[0].strip()
        
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                parsed_date = datetime.strptime(clean_date, fmt).date()
                print(f"[DEBUG] contract_service: Date parsée avec succès ({parsed_date}).")
                logger.debug(f"Date '{clean_date}' parsée avec succès : {parsed_date}")
                return parsed_date
            except (ValueError, TypeError):
                continue
        print(f"[ERROR] contract_service: Format de date inconnu pour '{date_str}'.")
        logger.warning(f"Échec du parsing de la date : '{date_str}' avec les formats connus.")
        return None