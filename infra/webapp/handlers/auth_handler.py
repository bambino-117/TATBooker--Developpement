import logging
from typing import Any, Dict, Optional, List

from infra.webapp.session_manager import SessionManager
from infra.webapp.ui_delegate import WebUIDelegate

logger = logging.getLogger(__name__)

class AuthHandler:
    """
    Handler pour toutes les opérations liées à l'authentification et à la gestion des utilisateurs.
    """
    def __init__(self,
                 session_manager: SessionManager,
                 ui_delegate: WebUIDelegate,
                 window_manager: Any,
                 service_locator: Any,
                 controller: Any):
        self._session = session_manager
        self._ui = ui_delegate
        self._window_manager = window_manager
        self._sl = service_locator
        self._controller = controller
        logger.info("AuthHandler initialized.")

    @property
    def _user_service(self):
        return self._sl.get('user_service')

    @property
    def _session_state_service(self):
        return self._sl.get('session_state_service') if self._sl.has('session_state_service') else None

    def login(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Tente de connecter un utilisateur."""
        logger.info(f"Tentative de connexion pour l'identifiant : {username}")
        user_svc = self._user_service
        user = user_svc.get_user_by_identifier(username)

        if user and user_svc.verify_password(user.get('password_hash', ''), password):
            logger.info(f"Authentification réussie pour l'utilisateur ID: {user['id']}")
            self._session.set_user(user['id'], user['username'], user['role'])
            user_svc.update_last_login(user['id'])

            user_data = user_svc.get_user_data_for_session(user['id'])

            sss = self._session_state_service
            if sss and sss.is_session_restore_enabled(user['id']):
                previous_state = sss.load_state(user['id'])
                if previous_state:
                    user_data['previous_state'] = previous_state

            return user_data

        logger.warning(f"Échec de l'authentification pour l'identifiant : {username}")
        return None

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Récupère les informations de l'utilisateur actuellement connecté."""
        user_id = self._session.user_id
        if not user_id:
            return None
        return self._user_service.get_user_data_for_session(user_id)

    def get_staff_list(self) -> List[Dict[str, Any]]:
        """Retourne la liste de tous les utilisateurs (staff)."""
        if self._session.role not in ['Admin', 'Company']:
            self._ui.show_toast("Accès refusé.", "error")
            return []
        return self._user_service.get_all_users()

    def add_user(self, **kwargs) -> bool:
        if self._session.role not in ['Admin', 'Company']:
            return False
        return self._user_service.create_user(**kwargs)

    def update_user(self, user_id: int, **kwargs) -> bool:
        if self._session.role not in ['Admin', 'Company']:
            return False
        return self._user_service.update_user(user_id, **kwargs)

    def delete_user(self, user_id: int) -> bool:
        if self._session.role not in ['Admin', 'Company'] or user_id == self._session.user_id:
            return False
        return self._user_service.delete_user(user_id)

    def reset_user_password(self, user_id: int) -> Optional[str]:
        if self._session.role not in ['Admin', 'Company']:
            return None
        return self._user_service.reset_password(user_id)

    def update_user_permissions(self, user_id: int, permissions: Dict) -> bool:
        if self._session.role not in ['Admin', 'Company']:
            return False
        return self._user_service.update_permissions(user_id, permissions)

    def generate_employee_id(self, user_id: int) -> Dict[str, Any]:
        """Génère un ID Employé unique. Réservé au rôle 'Company'."""
        if self._session.role != 'Company':
            self._ui.show_toast("Action non autorisée.", "error")
            return {'success': False, 'message': 'Action non autorisée.'}
        try:
            employee_id = self._user_service.generate_and_set_employee_id(user_id)
            if employee_id:
                sss = self._session_state_service
                if sss and self._session.user_id:
                    user_target = self._user_service.get_user_by_id(user_id)
                    sss.record_action(self._session.user_id, 'GENERATE_EMPLOYEE_ID', {
                        'target_user_id': user_id,
                        'target_username': user_target.get('username') if user_target else 'N/A',
                        'generated_id': employee_id
                    })
                return {'success': True, 'employee_id': employee_id}
            return {'success': False, 'message': "Impossible de générer un ID unique ou l'utilisateur a déjà un ID."}
        except Exception as e:
            logger.exception(f"Erreur génération ID employé pour user {user_id}")
            return {'success': False, 'message': str(e)}
