import logging
from typing import Dict, Any, Optional, List
from infra.webapp.controllers.base_controller import BaseController, require_permission

logger = logging.getLogger(__name__)

class StaffController(BaseController):
    """
    Contrôleur spécialisé pour la gestion du personnel, des utilisateurs et de la sécurité.
    Migré depuis AppController conformément à l'Objectif 68.
    """

    @require_permission("staff.view")
    def get_all_users(self) -> list:
        """Récupère la liste de tous les utilisateurs via le service dédié."""
        print("[DEBUG] StaffController.get_all_users() appelé.")
        logger.info("Requête de la liste complète des utilisateurs.")
        user_service = self.get_service("user_service")
        return user_service.get_all_users() if user_service else []

    @require_permission("staff.view")
    def get_users_list(self) -> List[Dict[str, Any]]:
        """Récupère la liste formatée pour l'UI."""
        print("[DEBUG] StaffController.get_users_list() appelé.")
        return self._ui_orchestrator.get_users_list()

    def on_login_success(self, session: Dict[str, Any]) -> None:
        """Gère la logique post-connexion réussie."""
        svc = self.get_service('user_service')
        if svc:
            svc.on_login_success(self._ui_orchestrator, session)

    @require_permission("staff.manage")
    def update_user(self, user_id: int, role: str, email: str) -> bool:
        """Met à jour les informations de base d'un utilisateur."""
        print(f"[DEBUG] StaffController.update_user() pour ID {user_id}.")
        return self._ui_orchestrator.update_user(user_id, role, email)

    @require_permission("staff.manage")
    def update_permissions(self, user_id: int, perms_dict: dict) -> bool:
        """Met à jour les permissions granulaires."""
        print(f"[DEBUG] StaffController.update_permissions() pour ID {user_id}.")
        return self._ui_orchestrator.update_user_permissions(user_id, perms_dict)

    @require_permission("staff.manage")
    def reset_password(self, user_id: int) -> Optional[str]:
        """Réinitialise le mot de passe d'un utilisateur."""
        print(f"[DEBUG] StaffController.reset_password() pour ID {user_id}.")
        return self._ui_orchestrator.reset_user_password(user_id)

    @require_permission("staff.sudo")
    def activate_sudo(self, username: str) -> None:
        """Active l'impersonnalisation via le service utilisateur."""
        user_service = self.get_service("user_service")
        if user_service:
            user_service.activate_sudo(self._ui_orchestrator, username)

    @require_permission("staff.manage")
    def add_user(self, user_data: Dict[str, Any]) -> bool:
        """Ajoute un nouvel utilisateur au système."""
        print(f"[DEBUG] StaffController.add_user() pour '{user_data.get('username')}'.")
        logger.info(f"Tentative de création d'utilisateur : {user_data.get('username')}")
        user_service = self.get_service("user_service")
        if not user_service:
            return False
            
        success = user_service.create_user(user_data)
        if success:
            self.record_activity("ADD_USER", f"Utilisateur {user_data.get('username')} ajouté.", "SECURITY")
            self._ui_orchestrator._show_feedback("Succès", "Utilisateur créé avec succès.")
            logger.info(f"Utilisateur '{user_data.get('username')}' créé avec succès.")
        else:
            logger.error(f"Échec de la création de l'utilisateur '{user_data.get('username')}'.")
        return success

    @require_permission("staff.manage")
    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur du système."""
        print(f"[DEBUG] StaffController.delete_user() pour ID {user_id}.")
        logger.info(f"Demande de suppression de l'utilisateur ID : {user_id}")
        user_service = self.get_service("user_service")
        if not user_service:
            return False

        success = user_service.remove_user(user_id)
        if success:
            self.record_activity("DELETE_USER", f"ID Utilisateur {user_id} supprimé.", "SECURITY")
            self._ui_orchestrator._show_feedback("Succès", "Utilisateur supprimé.")
            logger.info(f"Utilisateur ID {user_id} supprimé.")
        else:
            logger.error(f"Échec de suppression pour l'utilisateur ID {user_id}.")
        return success

    def approve_access(self, request_id, user_id, permission):
        success = self.access_service.handle_approval(request_id, user_id, permission, self.admin_id)
        if success:
            self._ui_orchestrator._show_feedback("Succès", "Demande d'accès approuvée.")
            self._ui_orchestrator.refresh_access_requests()

    @require_permission("staff.sudo")
    def toggle_sudo_mode(self, target_user_id: Optional[int] = None) -> bool:
        """
        Active ou désactive le mode Sudo (Impersonnalisation).
        """
        print(f"[DEBUG] StaffController.toggle_sudo_mode(target={target_user_id})")
        auth_service = self.get_service("auth_service")
        if not auth_service:
            return False

        if target_user_id:
            success = auth_service.impersonate_user(target_user_id)
            if success:
                logger.info(f"Mode SUDO activé vers ID {target_user_id}.")
                self.record_activity("SUDO_START", f"Sudo vers ID {target_user_id}", "SECURITY")
                self._ui_orchestrator._show_feedback("Mode Sudo", "Session administrateur active.", "WARNING")
            else:
                logger.error(f"Échec du passage en mode SUDO vers ID {target_user_id}.")
        else:
            success = auth_service.restore_session()
            if success:
                logger.info("Mode SUDO désactivé, session originale restaurée.")
                self.record_activity("SUDO_STOP", "Retour à la session originale", "SECURITY")
                self._ui_orchestrator._show_feedback("Mode Sudo", "Retour à la session normale.")

        return success