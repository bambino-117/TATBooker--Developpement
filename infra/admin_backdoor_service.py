import logging
import datas.database_manager as db_mgr
from infra.activity_service import record_activity

logger = logging.getLogger(__name__)

class AdminBackdoorService:
    """
    Gère la logique d'impersonnalisation (Mode Sudo).
    Permet aux administrateurs de tester l'interface avec les droits d'un collaborateur.
    """
    
    def __init__(self):
        self.is_sudo_active = False
        self.original_session = {} # Stockage complet de la session admin
        print("[DEBUG] admin_backdoor_service: Initialisation du service Sudo (Backdoor).")

    def sudo_as(self, app_controller, username: str):
        """
        Prépare une session d'impersonnalisation pour l'utilisateur spécifié.
        Retourne un dictionnaire de session ou None en cas d'échec.
        """
        print(f"[DEBUG] admin_backdoor_service: Tentative d'impersonnalisation vers '{username}'.")
        if app_controller.ui.current_user_role not in ["Admin", "Company"]:
            print("[ERROR] admin_backdoor_service: Tentative de Sudo non autorisée.")
            logger.warning("Tentative de Sudo non autorisée.")
            return None

        # Recherche de l'utilisateur cible en base
        query = "SELECT id, role, username FROM users WHERE username = ?"
        res = db_mgr.execute_query(query, (username,), fetch=True)
        
        if not res:
            print(f"[ERROR] admin_backdoor_service: Sudo impossible : l'utilisateur '{username}' n'existe pas.")
            logger.error(f"Sudo impossible : l'utilisateur '{username}' n'existe pas.")
            return None

        target = res[0]
        self.is_sudo_active = True
        
        # Sauvegarde de la session admin actuelle
        self.original_session = {
            "user_id": app_controller.ui.current_user_id,
            "role": app_controller.ui.current_user_role,
            "username": app_controller.ui.current_username
        }
        
        msg = f"Mode SUDO activé : Admin {self.original_session['username']} -> User {target['username']}"
        print(f"[DEBUG] admin_backdoor_service: {msg}")
        logger.info(msg)
        record_activity(self.original_session['user_id'], "SUDO_START", msg)
        
        # Retourne la nouvelle session (le UserService s'occupera de l'UI)
        return {
            "user_id": target['id'],
            "role": target['role'],
            "username": target['username']
        }

    def exit_sudo(self, app_controller):
        """Restaure les informations de la session administrateur d'origine."""
        print("[DEBUG] admin_backdoor_service: Demande de sortie du mode Sudo.")
        if self.is_sudo_active:
            record_activity(self.original_session['user_id'], "SUDO_END", "Fin du mode Sudo.")
            self.is_sudo_active = False
            session = self.original_session.copy()
            self.original_session = {}
            print(f"[DEBUG] admin_backdoor_service: Session restaurée pour {session['username']}.")
            logger.info(f"Session restaurée pour {session['username']}")
            return session
        return None