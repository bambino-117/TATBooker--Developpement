import logging
from typing import Any, Dict

from infra.webapp.base_handler import BaseHandler

logger = logging.getLogger(__name__)

class SessionHandler(BaseHandler):
    """
    Gère les actions liées à la session utilisateur, comme la sauvegarde
    et la restauration de l'état de l'application.
    """

    def save_state(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reçoit l'état de l'interface depuis le frontend et le sauvegarde.
        """
        user_id = self.session_manager.get_user_id()
        if not user_id:
            return {"success": False, "error": "Utilisateur non authentifié."}

        session_state_service = self.service_locator.get('session_state_service')
        success = session_state_service.save_session_state(user_id, payload)
        return {"success": success}

    def clear_state(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Efface l'état de session sauvegardé pour l'utilisateur courant.
        """
        user_id = self.session_manager.get_user_id()
        if not user_id:
            return {"success": False, "error": "Utilisateur non authentifié."}

        session_state_service = self.service_locator.get('session_state_service')
        success = session_state_service.clear_session_state(user_id)
        return {"success": success}

    def get_session_settings(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Récupère les paramètres de session pour l'onglet des réglages."""
        settings_service = self.service_locator.get('settings_service')
        return {
            "success": True,
            "restore_on_login": settings_service.get_setting("Session", "restore_on_login", "False") == "True",
            "state_directory": settings_service.get_setting("Session", "state_directory", "")
        }

    def save_session_settings(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Sauvegarde les paramètres de session depuis l'onglet des réglages."""
        settings_service = self.service_locator.get('settings_service')
        
        restore_on_login = payload.get("restore_on_login", False)
        state_directory = payload.get("state_directory", "")

        settings_service.save_setting("Session", "restore_on_login", str(restore_on_login))
        settings_service.save_setting("Session", "state_directory", state_directory)

        return {"success": True}