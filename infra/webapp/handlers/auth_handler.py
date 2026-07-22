import logging
from typing import Any, Dict, Optional, List

from core.services.user_service import UserService
from core.services.session_state_service import SessionStateService
from infra.webapp.session_manager import SessionManager
from infra.webapp.ui_delegate import WebUIDelegate

logger = logging.getLogger(__name__)

class AuthHandler:
    """
    Handler pour toutes les opérations liées à l'authentification et à la gestion des utilisateurs.
    """
    def __init__(self, 
                 user_service: UserService, 
                 session_manager: SessionManager,
                 session_state_service: SessionStateService,
                 ui_delegate: WebUIDelegate):
        self._user_service = user_service
        self._session_manager = session_manager
        self._session_state_service = session_state_service
        self._ui = ui_delegate
        logger.info("AuthHandler initialized.")

    def login(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Tente de connecter un utilisateur avec un identifiant (username ou employee_id).

        Args:
            username: L'identifiant de l'utilisateur (peut être le login ou l'ID Employé).
            password: Le mot de passe de l'utilisateur.

        Returns:
            Un dictionnaire avec les données de l'utilisateur si la connexion réussit, sinon None.
        """
        logger.info(f"Tentative de connexion pour l'identifiant : {username}")
        
        # Utilise la nouvelle méthode pour trouver l'utilisateur par username OU employee_id
        user = self._user_service.get_user_by_identifier(username)

        if user and self._user_service.verify_password(user.get('password_hash', ''), password):
            logger.info(f"Authentification réussie pour l'utilisateur ID: {user['id']}")
            
            self._session_manager.set_current_user(user['id'], user['role'], user['username'])
            self._user_service.update_last_login(user['id'])

            # Préparation des données à renvoyer au frontend
            user_data_for_frontend = self._user_service.get_user_data_for_session(user['id'])

            # Vérifier si la restauration de session est active
            should_restore = self._session_state_service.is_session_restore_enabled(user['id'])
            if should_restore:
                logger.info(f"Restauration de session activée pour l'utilisateur {user['id']}.")
                previous_state = self._session_state_service.load_state(user['id'])
                if previous_state:
                    logger.debug(f"État précédent trouvé : {previous_state}")
                    user_data_for_frontend['previous_state'] = previous_state
            
            return user_data_for_frontend

        logger.warning(f"Échec de l'authentification pour l'identifiant : {username}")
        return None

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Récupère les informations de l'utilisateur actuellement connecté."""
        user_id = self._session_manager.get_current_user_id()
        if not user_id:
            logger.warning("get_current_user: Aucun utilisateur dans la session.")
            return None
        
        logger.debug(f"Récupération des données pour l'utilisateur de session ID: {user_id}")
        return self._user_service.get_user_data_for_session(user_id)

    def get_staff_list(self) -> List[Dict[str, Any]]:
        """Retourne la liste de tous les utilisateurs (staff)."""
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company']:
            self._ui.show_toast("Accès refusé.", "error")
            return []
        return self._user_service.get_all_users()

    def add_user(self, **kwargs) -> bool:
        """Ajoute un nouvel utilisateur."""
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company']:
            return False
        return self._user_service.create_user(**kwargs)

    def update_user(self, user_id: int, **kwargs) -> bool:
        """Met à jour les informations d'un utilisateur."""
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company']:
            return False
        return self._user_service.update_user(user_id, **kwargs)

    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur."""
        current_user_id = self._session_manager.get_current_user_id()
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company'] or user_id == current_user_id:
            return False
        return self._user_service.delete_user(user_id)

    def reset_user_password(self, user_id: int) -> Optional[str]:
        """Réinitialise le mot de passe d'un utilisateur."""
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company']:
            return None
        return self._user_service.reset_password(user_id)

    def update_user_permissions(self, user_id: int, permissions: Dict) -> bool:
        """Met à jour les permissions JSON d'un utilisateur."""
        if self._session_manager.get_current_user_role() not in ['Admin', 'Company']:
            return False
        return self._user_service.update_permissions(user_id, permissions)

    def generate_employee_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Génère un ID Employé unique pour un utilisateur.
        Réservé au rôle 'Company'.
        """
        if self._session_manager.get_current_user_role() != 'Company':
            logger.warning(f"Tentative non autorisée de génération d'ID employé par l'utilisateur ID {self._session_manager.get_current_user_id()}")
            self._ui.show_toast("Action non autorisée.", "error")
            return {'success': False, 'message': 'Action non autorisée.'}

        try:
            employee_id = self._user_service.generate_and_set_employee_id(user_id)
            if employee_id:
                logger.info(f"ID Employé {employee_id} généré pour l'utilisateur ID {user_id}")
                
                # Enregistrement de l'action dans le journal de session
                operator_id = self._session_manager.get_current_user_id()
                if operator_id and self._session_state_service:
                    user_target = self._user_service.get_user_by_id(user_id)
                    details = {
                        'target_user_id': user_id,
                        'target_username': user_target.get('username') if user_target else 'N/A',
                        'generated_id': employee_id
                    }
                    self._session_state_service.record_action(operator_id, 'GENERATE_EMPLOYEE_ID', details)

                return {'success': True, 'employee_id': employee_id}
            else:
                logger.error(f"Échec de la génération de l'ID employé pour l'utilisateur ID {user_id}")
                return {'success': False, 'message': 'Impossible de générer un ID unique ou l\'utilisateur a déjà un ID.'}
        except Exception as e:
            logger.exception(f"Erreur lors de la génération de l'ID employé pour l'utilisateur ID {user_id}")
            return {'success': False, 'message': str(e)}