import logging
import json
import secrets
from datetime import datetime
import datas.database_manager as db_mgr

logger = logging.getLogger(__name__)

class AvailabilityRequestService:
    """
    Gère les requêtes de disponibilité pour les partenaires sans calendrier numérique (Objectif 28).
    Permet de créer des blocages provisoires et de générer des tokens de validation.
    """
    def __init__(self) -> None:
        print("[DEBUG] availability_request_service: Initialisation du service de requêtes de disponibilité.")
    
    @staticmethod
    def create_request(partner_id: int, start_date: str, end_date: str, tour_id: int = None, user_id: int = 1):
        """
        Crée une entrée provisoire dans la base de données et génère un token de validation (Obj 28).
        """
        print(f"[DEBUG] availability_request_service: Création d'une requête provisoire pour le partenaire {partner_id}.")
        token = secrets.token_urlsafe(16)
        
        try:
            # 1. Enregistrement de la requête
            query_req = """
                INSERT INTO availability_requests (partner_id, date_start, date_end, requester_id, token, status, tour_id)
                VALUES (?, ?, ?, ?, ?, 'PENDING', ?)
            """
            db_mgr.execute_query(query_req, (partner_id, start_date, end_date, user_id, token, tour_id))
            
            # 2. Création du blocage provisoire dans le calendrier interne
            # Harmonisation avec le schéma 'disponibilites' utilisé par AvailabilityService
            query_block = """
                INSERT INTO disponibilites (partenaire_id, start, end, status, summary, source)
                VALUES (?, ?, ?, 'busy', ?, 'provisional_booking')
            """
            comment = f"En attente de confirmation (Req ID: {token[:8]})"
            db_mgr.execute_query(query_block, (partner_id, start_date, end_date, comment))
            
            print(f"[DEBUG] availability_request_service: Réservation provisoire créée (Token: {token[:8]}).")
            logger.info(f"✓ Réservation provisoire créée pour le partenaire {partner_id} (Token: {token[:8]})")
            return token
        except Exception as e:
            print(f"[ERROR] availability_request_service: Échec de la création de requête : {e}")
            logger.error(f"❌ Erreur lors de la création de la requête de disponibilité : {e}")
            return None

    @staticmethod
    def send_notification(token: str):
        """
        Simule l'envoi d'une notification au partenaire pour valider la disponibilité (Obj 28).
        """
        logger.info(f"✉︎ Notification envoyée au partenaire pour le token {token[:8]}")
        print(f"[DEBUG] availability_request_service: Notification envoyée pour le token {token[:8]}.")

    @staticmethod
    def validate_request(token: str):
        """
        Simule l'interface de validation rapide : passe le statut à CONFIRMED.
        """
        print(f"[DEBUG] availability_request_service: Validation de la requête {token[:8]}...")
        try:
            db_mgr.execute_query("UPDATE availability_requests SET status = 'CONFIRMED' WHERE token = ?", (token,))
            db_mgr.execute_query("UPDATE disponibilites SET status = 'confirmed' WHERE summary LIKE ?", (f"%{token[:8]}%",))
            
            print(f"[DEBUG] availability_request_service: Requête {token[:8]} validée avec succès.")
            logger.info(f"✧ Requête {token[:8]} confirmée par le partenaire.")
            return True
        except Exception as e:
            print(f"[ERROR] availability_request_service: Échec de la validation du token {token[:8]} : {e}")
            logger.error(f"Erreur validation token: {e}")
            return False