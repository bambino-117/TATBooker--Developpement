import logging
import json
from datetime import datetime, timedelta
import datas.database_manager as db_mgr
import infra.activity_service as activity_svc
import core.permission_service as perms_svc
import infra.login_service as login_svc

logger = logging.getLogger(__name__)

class AccessRequestService:
    """
    Gère les demandes d'accès temporaires ou granulaires (Objectif 48).
    """

    @staticmethod
    def create_request(user_id: int, username: str, permission_name: str) -> bool:
        """
        Enregistre une nouvelle demande d'accès dans l'audit trail et
        prépare la notification pour le profil Company.
        """
        print(f"[DEBUG] access_request_service: Nouvelle demande d'accès initiée par '{username}' pour '{permission_name}'.")
        try:
            # 1. Enregistrement dans l'Audit Trail pour traçabilité immédiate
            activity_svc.record_activity(
                user_id=user_id,
                action=f"REQUEST_ACCESS_{permission_name}",
                details=f"L'utilisateur {username} sollicite l'accès à {permission_name}.",
                category="SECURITY"
            )

            # 2. Log technique pour le debug
            logger.info(f"🔑 Demande d'accès créée en base : User {user_id} -> {permission_name}")

            # Note: Dans une version future, on pourrait insérer ici dans une table
            # 'pending_requests' pour une modale d'approbation côté Company.

            return True
        except Exception as e:
            print(f"[ERROR] access_request_service: Échec de la création de la demande : {e}")
            logger.error(f"Erreur lors de la création de la demande d'accès : {e}")
            return False

    @staticmethod
    def get_pending_requests():
        """
        Récupère les demandes d'accès depuis l'audit trail.
        Note: On filtre les actions commençant par REQUEST_ACCESS.
        """
        print("[DEBUG] access_request_service: Récupération des demandes d'accès en attente...")
        logger.info("Interrogation de l'audit trail pour les requêtes en attente.")
        query = """
            SELECT a.id, a.user_id, u.username, a.action, a.timestamp 
            FROM audit_trail a
            JOIN users u ON a.user_id = u.id
            WHERE a.action LIKE 'REQUEST_ACCESS_%'
            ORDER BY a.timestamp DESC
        """
        rows = db_mgr.execute_query(query, fetch=True) or []
        print(f"[DEBUG] access_request_service: {len(rows)} demande(s) en attente trouvée(s).")
        return rows

    @staticmethod
    def handle_approval(request_id: int, user_id: int, permission_name: str, operator_id: int, approved: bool = True, duration_hours: int = None) -> bool:
        """
        Traite une demande : si approuvée, met à jour les permissions JSON de l'utilisateur (Obj 48).
        Si duration_hours est fourni, l'accès est temporaire.
        """
        status_str = "approbation" if approved else "refus"
        print(f"[DEBUG] access_request_service: Traitement demande {request_id} -> {status_str.upper()} (Opérateur: {operator_id}).")
        try:
            if approved:
                # 1. Récupérer les permissions actuelles
                current_perms = perms_svc.get_user_granular_permissions(user_id)

                # Sécurité : S'assurer que current_perms est un dictionnaire
                if not isinstance(current_perms, dict):
                    logger.warning(f"Structure de permissions corrompue pour User {user_id}, réinitialisation forcée.")
                    current_perms = {}

                # 2. Ajouter la nouvelle permission (Permanente ou Temporaire)
                if duration_hours:
                    expiration = datetime.now() + timedelta(hours=duration_hours)
                    current_perms[permission_name] = {
                        "value": True,
                        "expires_at": expiration.isoformat()
                    }
                    details = f"Accès temporaire ({duration_hours}h) accordé à ID {user_id} pour {permission_name}"
                    print(f"[DEBUG] access_request_service: Accès TEMPORAIRE ({duration_hours}h) accordé à l'utilisateur {user_id}.")
                else:
                    current_perms[permission_name] = True
                    details = f"Accès permanent accordé à ID {user_id} pour {permission_name}"
                    print(f"[DEBUG] access_request_service: Accès PERMANENT accordé à l'utilisateur {user_id}.")

                # 3. Sauvegarder via le login_service (qui gère l'audit SECURITY)
                logger.info(f"Mise à jour des droits : User {user_id} + {permission_name}")
                login_svc.update_user_permissions(user_id, current_perms, operator_id)
                
                action_type = f"APPROVED_{permission_name}"
            else:
                action_type = f"REJECTED_{permission_name}"
                details = f"Accès refusé à ID {user_id} pour {permission_name}"
                print(f"[DEBUG] access_request_service: Demande d'accès '{permission_name}' rejetée pour l'utilisateur {user_id}.")
                logger.info(f"🚫 Accès refusé : User {user_id} -> {permission_name} (Par Opérateur {operator_id}).")

            # 4. Tracer le traitement de la demande
            activity_svc.record_activity(operator_id, action_type, details, category="SECURITY")

            # 5. Nettoyage de la demande initiale
            print(f"[DEBUG] access_request_service: Nettoyage de la requête {request_id} dans l'audit trail.")
            db_mgr.execute_query("DELETE FROM audit_trail WHERE id = ?", (request_id,))

            return True
        except Exception as e:
            print(f"[ERROR] access_request_service: Erreur critique lors du handle_approval : {e}")
            logger.error(f"Erreur lors du traitement de l'approbation : {e}")
            return False