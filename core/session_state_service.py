import logging
import json
import os
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class SessionStateService:
    """
    Gère la persistance de l'état de la session utilisateur pour permettre
    de reprendre le travail là où il a été laissé.
    """
    def __init__(self, service_locator: Any):
        self.service_locator = service_locator
        self._state_dir = self._get_state_directory()

    def _get_state_directory(self) -> str:
        """Définit le répertoire de stockage des états de session."""
        settings_service = self.service_locator.get('settings_service')
        custom_path = settings_service.get_setting("Session", "state_directory")

        if custom_path and os.path.isdir(custom_path):
            logger.info(f"[SESSION] Utilisation du répertoire de session personnalisé : {custom_path}")
            state_path = custom_path
        else:
            system_service = self.service_locator.get('system_service')
            state_path = os.path.join(system_service.get_root_dir(), 'data', 'sessions')
            if custom_path:
                logger.warning(f"[SESSION] Le chemin personnalisé '{custom_path}' est invalide. Utilisation du chemin par défaut.")
        
        os.makedirs(state_path, exist_ok=True)
        return state_path

    def _get_session_filepath(self, user_id: int) -> str:
        """Retourne le chemin du fichier de session pour un utilisateur donné."""
        return os.path.join(self._state_dir, f"session_state_{user_id}.json")

    def save_session_state(self, user_id: int, state: Dict[str, Any]) -> bool:
        """Sauvegarde l'état actuel de la session de l'utilisateur dans un fichier JSON."""
        filepath = self._get_session_filepath(user_id)
        logger.info(f"[SESSION] Sauvegarde de l'état pour user_id {user_id} dans {filepath}")
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=4)
            return True
        except Exception as e:
            logger.error(f"[SESSION] Échec de la sauvegarde de l'état pour user_id {user_id}: {e}", exc_info=True)
            return False

    def load_session_state(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Charge le dernier état de session sauvegardé pour un utilisateur."""
        filepath = self._get_session_filepath(user_id)
        if not os.path.exists(filepath):
            logger.info(f"[SESSION] Aucun état de session précédent trouvé pour user_id {user_id}.")
            return None
        
        logger.info(f"[SESSION] Chargement de l'état pour user_id {user_id} depuis {filepath}")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"[SESSION] Échec du chargement de l'état pour user_id {user_id}: {e}", exc_info=True)
            return None

    def clear_session_state(self, user_id: int) -> bool:
        """Supprime le fichier d'état de session pour un utilisateur."""
        filepath = self._get_session_filepath(user_id)
        if os.path.exists(filepath):
            logger.info(f"[SESSION] Nettoyage de l'état de session pour user_id {user_id}.")
            os.remove(filepath)
            return True
        return False

    def is_session_restore_enabled(self, user_id: int) -> bool:
        """Vérifie si la restauration de session est activée pour un utilisateur."""
        try:
            settings_service = self.service_locator.get('settings_service')
            val = settings_service.get_setting("Session", "restore_on_login")
            return str(val).lower() in ('1', 'true', 'yes')
        except Exception:
            return False

    def load_state(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Alias pour load_session_state."""
        return self.load_session_state(user_id)

    def record_action(self, user_id: int, action: str, details: Dict[str, Any]) -> None:
        """Enregistre une action dans l'audit trail."""
        try:
            import infra.activity_service as activity_mgr
            activity_mgr.record_activity(user_id, action, str(details), category="SECURITY")
        except Exception as e:
            logger.warning(f"[SESSION] Impossible d'enregistrer l'action {action}: {e}")