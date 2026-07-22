import logging
import os
from typing import List, Any, Callable, Optional, Tuple, Dict

import datas.partner_service as ps_mgr
import infra.activity_service as activity_mgr

logger = logging.getLogger(__name__)

class PartnerActionService:
    """
    Service dédié aux actions groupées sur les partenaires (suppression, exportation, changement de type).
    Contient la logique métier, l'orchestration UI reste dans AppController.
    """
    def __init__(self) -> None:
        # Ce service ne doit pas interagir directement avec l'UI ou l'état de l'AppController.
        # Il fournit des méthodes que l'AppController peut appeler.
        pass

    def delete_partners(self, partner_names: List[str], user_id: int) -> bool:
        """
        Supprime un groupe de partenaires et enregistre l'activité.
        Retourne True si la suppression est réussie.
        """
        if not partner_names:
            return True
            
        count = len(partner_names)
        logger.info(f"[PARTNER_ACTION] Tentative de suppression de {count} partenaires (User: {user_id}).")
        try:
            if ps_mgr.bulk_delete_partners(partner_names):
                activity_mgr.record_activity(user_id, "BULK_DELETE", f"{count} partenaires")
                logger.info(f"[PARTNER_ACTION] {count} partenaires supprimés avec succès.")
                return True
            return False
        except Exception as e:
            logger.error(f"[PARTNER_ACTION] Erreur lors de la suppression groupée : {e}")
            return False

    def restore_partners(self, partner_names: List[str], user_id: int) -> bool:
        """
        Restaure un groupe de partenaires et enregistre l'activité.
        Retourne True si la restauration est réussie.
        """
        if not partner_names:
            return True
            
        count = len(partner_names)
        logger.info(f"[PARTNER_ACTION] Tentative de restauration de {count} partenaires (User: {user_id}).")
        try:
            if ps_mgr.restore_partners(partner_names):
                activity_mgr.record_activity(user_id, "BULK_RESTORE", f"{count} partenaires")
                logger.info(f"[PARTNER_ACTION] {count} partenaires restaurés avec succès.")
                return True
            return False
        except Exception as e:
            logger.error(f"[PARTNER_ACTION] Erreur lors de la restauration groupée : {e}")
            return False

    def export_partners_to_json(self, partner_names: List[str], path: str, user_id: int) -> bool:
        """Exporte une sélection de partenaires vers un fichier JSON et enregistre l'activité."""
        if not partner_names:
            return False
            
        count = len(partner_names)
        logger.info(f"[PARTNER_ACTION] Exportation de {count} partenaires vers {path} (User: {user_id}).")
        try:
            # Sécurité : S'assurer que le dossier de destination existe
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            
            if ps_mgr.export_selected_partners_to_json(partner_names, path):
                activity_mgr.record_activity(user_id, "BULK_EXPORT", f"{count} partenaires")
                logger.info(f"[PARTNER_ACTION] {count} partenaires exportés avec succès.")
                return True
            return False
        except Exception as e:
            logger.error(f"[PARTNER_ACTION] Erreur lors de l'exportation groupée : {e}")
            return False

    def bulk_update_partners_type(self, partner_names: List[str], new_type: str, user_id: int) -> bool:
        """Met à jour le type de plusieurs partenaires et enregistre l'activité."""
        if not partner_names:
            return True
            
        count = len(partner_names)
        logger.info(f"[PARTNER_ACTION] Mise à jour du type ({new_type}) pour {count} partenaires.")
        try:
            if ps_mgr.bulk_update_partners_type(partner_names, new_type):
                activity_mgr.record_activity(user_id, "BULK_TYPE_CHANGE", f"{count} partenaires vers {new_type}")
                logger.info(f"[PARTNER_ACTION] Mise à jour groupée réussie.")
                return True
            return False
        except Exception as e:
            logger.error(f"[PARTNER_ACTION] Erreur lors de la mise à jour groupée : {e}")
            return False