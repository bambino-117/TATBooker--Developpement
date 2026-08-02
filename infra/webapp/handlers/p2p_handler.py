import logging
from infra.service_locator import ServiceLocator
import threading
import json
import uuid
from infra.activity_service import record_activity, LogLevel

logger = logging.getLogger(__name__)

class P2PHandler:
    """
    Handler pour les fonctionnalités Peer-to-Peer (P2P).
    Expose les services de découverte, de messagerie et de transfert.
    """

    def __init__(self, service_locator: ServiceLocator):
        self.service_locator = service_locator
        logger.debug("[P2PHandler] Instance créée.")

    def get_online_peers(self):
        """
        Récupère la liste des utilisateurs actuellement en ligne sur le réseau local.
        """
        if not self.service_locator.has('p2p_service'):
            logger.warning("[P2PHandler] Le service de découverte P2P n'est pas démarré.")
            return {"success": False, "error": "Le service P2P n'est pas actif."}

        try:
            p2p_service = self.service_locator.get('p2p_service')
            peers = p2p_service.get_peers()
            peer_list = list(peers.values())
            
            logger.info(f"[P2PHandler] {len(peer_list)} pair(s) en ligne retourné(s).")
            return {"success": True, "data": peer_list}
        except Exception as e:
            logger.error(f"[P2PHandler] Erreur lors de la récupération des pairs : {e}", exc_info=True)
            return {"success": False, "error": "Erreur interne du serveur P2P."}

    def send_file_to_peer(self, peer_employee_id: str, file_path: str):
        """
        Initie l'envoi d'un fichier à un pair spécifique.
        """
        if not self.service_locator.has('p2p_service') or not self.service_locator.has('p2p_file_service'):
            logger.warning("[P2PHandler] Les services P2P ne sont pas tous démarrés.")
            return {"success": False, "error": "Les services P2P ne sont pas actifs."}

        try:
            p2p_discovery_service = self.service_locator.get('p2p_service')
            p2p_file_service = self.service_locator.get('p2p_file_service')
            
            peers = p2p_discovery_service.get_peers()
            peer_info = peers.get(peer_employee_id)

            if not peer_info or 'ip_address' not in peer_info:
                return {"success": False, "error": f"Le pair '{peer_employee_id}' est introuvable ou hors ligne."}

            peer_ip = peer_info['ip_address']
            
            # L'envoi se fait dans un thread pour ne pas bloquer le handler
            threading.Thread(
                target=p2p_file_service.send_file, 
                args=(peer_ip, file_path), 
                daemon=True
            ).start()

            return {"success": True, "message": "Transfert de fichier initié."}
        except Exception as e:
            logger.error(f"[P2PHandler] Erreur lors de l'initiation du transfert de fichier : {e}", exc_info=True)
            return {"success": False, "error": "Erreur interne lors de l'envoi du fichier."}

    def send_p2p_message(self, recipient_employee_id: str, message: str):
        """
        Envoie un message de chat à un pair et applique les règles de sécurité.
        """
        session_manager = self.service_locator.get('session_manager')
        sender_user = session_manager.get_current_user()

        if not sender_user:
            return {"success": False, "error": "Utilisateur non authentifié."}

        if not self.service_locator.has('p2p_service'):
            return {"success": False, "error": "Le service P2P n'est pas actif."}

        p2p_service = self.service_locator.get('p2p_service')
        all_peers = p2p_service.get_peers()
        
        recipient_info = all_peers.get(recipient_employee_id)
        if not recipient_info:
            return {"success": False, "error": f"Le destinataire '{recipient_employee_id}' est introuvable."}

        # --- Règle de sécurité : Employee <-> Employee interdit ---
        sender_role = sender_user.get('role')
        recipient_role = recipient_info.get('role')
        if sender_role == 'Employee' and recipient_role == 'Employee':
            record_activity(
                user_id=sender_user.get('id'),
                action="P2P_MESSAGE_BLOCKED",
                details=f"Tentative d'envoi de message à l'employé {recipient_employee_id}",
                level=LogLevel.CRITICAL
            )
            return {"success": False, "error": "Les employés ne peuvent pas communiquer entre eux."}
        
        # Préparation et envoi du message
        try:
            payload = {
                "type": "chat_message",
                "sender": {
                    "user_id": sender_user.get('id'),
                    "employee_id": sender_user.get('employee_id'),
                    "role": sender_role
                },
                "message": message
            }
            p2p_service.send_message(recipient_info['ip_address'], payload)
            
            return {"success": True}
        except Exception as e:
            logger.error(f"[P2PHandler] Erreur lors de l'envoi du message P2P : {e}", exc_info=True)
            return {"success": False, "error": "Erreur interne lors de l'envoi du message."}

    def mediate_group_chat(self, participants: list):
        """
        Crée un groupe de discussion à la demande d'un manager et envoie les invitations.
        """
        session_manager = self.service_locator.get('session_manager')
        manager_user = session_manager.get_current_user()

        if not manager_user or manager_user.get('role') not in ['Company', 'Admin']:
            return {"success": False, "error": "Permission refusée pour créer un groupe."}

        if not self.service_locator.has('p2p_service'):
            return {"success": False, "error": "Le service P2P n'est pas actif."}

        p2p_service = self.service_locator.get('p2p_service')
        all_peers = p2p_service.get_peers()

        participant_ids = [p.get('employee_id') for p in participants]
        
        # Log the mediation action
        record_activity(
            user_id=manager_user.get('id'),
            action="GROUP_CHAT_MEDIATION",
            details=f"Création d'un groupe de discussion avec : {', '.join(participant_ids)}",
            level=LogLevel.INFO
        )

        # Create a unique group ID and prepare the invitation payload
        group_id = str(uuid.uuid4())
        invite_payload = {
            "type": "group_invite",
            "group_id": group_id,
            "initiator": manager_user.get('employee_id'),
            "members": participants
        }

        # Send the invite to each participant
        for participant in participants:
            peer_info = all_peers.get(participant.get('employee_id'))
            if peer_info and 'ip_address' in peer_info:
                p2p_service.send_message(peer_info['ip_address'], invite_payload)
            else:
                logger.warning(f"[P2PHandler] Impossible d'envoyer l'invitation au pair introuvable: {participant.get('employee_id')}")

        return {"success": True, "message": "Invitations de groupe envoyées."}