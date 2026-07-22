import logging
import os
from typing import Tuple

import datas.partner_service as ps_mgr
import datas.settings_service as settings_mgr
import infra.activity_service as activity_mgr

logger = logging.getLogger(__name__)

class DataManagementService:
    """
    Service gérant l'import/export massif de données et la maintenance des fichiers.
    Centralise la logique métier de transfert de données et l'audit associé.
    """
    def __init__(self) -> None:
        pass

    def import_partners_from_csv(self, file_path: str, user_id: int) -> Tuple[bool, str, int]:
        """Importe des partenaires depuis un CSV et enregistre l'activité."""
        logger.info(f"[DATA_MGMT] Importation de partenaires depuis {file_path} (User ID: {user_id})")
        try:
            if not os.path.exists(file_path):
                return False, f"Le fichier '{file_path}' n'existe pas.", 0

            success, report, success_count, _, _ = ps_mgr.import_from_csv(file_path)
            
            if success_count > 0:
                activity_mgr.record_activity(user_id, "IMPORT_DATA", f"Succès: {success_count} partenaires")
                
            return success, report, success_count
        except Exception as e:
            logger.error(f"[DATA_MGMT] Erreur fatale lors de l'importation CSV : {e}", exc_info=True)
            return False, f"Erreur système lors de l'importation : {e}", 0

    def export_catalog(self, file_path: str, user_id: int) -> bool:
        """Exporte le catalogue complet en JSON et enregistre l'activité."""
        try:
            # S'assurer que le dossier parent existe
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
            if ps_mgr.export_partners_to_json(file_path):
                activity_mgr.record_activity(user_id, "EXPORT_CATALOG", "Export catalogue complet")
                return True
            return False
        except Exception as e:
            logger.error(f"[DATA_MGMT] Erreur lors de l'export du catalogue : {e}")
            return False

    def export_audit_logs(self, file_path: str, user_id: int) -> bool:
        """Exporte le journal d'audit en CSV et enregistre l'activité."""
        try:
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
            if activity_mgr.export_activities_to_csv(file_path):
                activity_mgr.record_activity(user_id, "EXPORT_LOGS", "Export journal audit")
                return True
            return False
        except Exception as e:
            logger.error(f"[DATA_MGMT] Erreur lors de l'export des logs : {e}")
            return False

    def export_settings_backup(self, file_path: str, user_id: int) -> bool:
        """Exporte les paramètres en JSON (Backup) et enregistre l'activité."""
        try:
            os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
            if settings_mgr.export_settings_to_json(file_path):
                activity_mgr.record_activity(user_id, "EXPORT_SETTINGS", "Export paramètres backup")
                return True
            return False
        except Exception as e:
            logger.error(f"[DATA_MGMT] Erreur lors de l'export des paramètres : {e}")
            return False