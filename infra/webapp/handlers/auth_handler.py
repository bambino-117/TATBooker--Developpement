import logging
from typing import Any, Dict, Optional, List

import infra.login_service as login_svc
import infra.activity_service as activity_svc
from infra.webapp.session_manager import SessionManager
from infra.webapp.ui_delegate import WebUIDelegate
from infra.webapp.window_manager import WindowManager
from core.encryption_service import EncryptionService
from infra.service_locator import ServiceLocator
from core.legal_info_service import LegalInfoService
import core.license_service as license_service
from core.p2p_discovery_service import P2PDiscoveryService
from core.p2p_file_transfer_service import P2PFileTransferService
import datas.settings_service as settings_service



logger = logging.getLogger(__name__)

class AuthHandler:
    """Gère l'authentification, la session et les transitions de fenêtres."""

    def __init__(self, session_manager: SessionManager, ui_delegate: WebUIDelegate, window_manager: WindowManager, service_locator: ServiceLocator, controller: Any, safe_mode=False):
        self.session = session_manager
        self.ui = ui_delegate
        self.windows = window_manager
        self.service_locator = service_locator
        self.controller = controller
        self.safe_mode = safe_mode

    def login(self, *args, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Gère la tentative de connexion depuis l'interface web.
        Accepte deux signatures :
        1. login(username, password) - appel direct depuis splash.js
        2. login(payload={'identifier':..., 'password':...}) - appel via execute()
        """
        # Déterminer la signature utilisée
        if args and len(args) == 2:
            # Signature 1: login(username, password)
            identifier, password = args[0], args[1]
        elif kwargs:
            # Signature 2: login(payload={...}) via execute()
            if 'payload' in kwargs:
                payload = kwargs['payload']
                identifier = payload.get('identifier')
                password = payload.get('password')
            else:
                # Signature 3: login(identifier=..., password=...) via execute() avec kwargs
                identifier = kwargs.get('identifier')
                password = kwargs.get('password')
        else:
            logger.warning("[AUTH_HANDLER] Tentative de login avec signature invalide.")
            return None

        if not identifier or not password:
            logger.warning("[AUTH_HANDLER] Tentative de login avec identifiants incomplets.")
            return None

        user_session = login_svc.authenticate(identifier, password)

        if user_session:
            # Ajouter l'état du mode sans échec à la réponse de session
            user_session['is_safe_mode'] = self.safe_mode

            self.session.start_session(user_session)
            activity_svc.record_activity(user_session['user_id'], "LOGIN", "Connexion réussie via WebApp")
            
            # --- Démarrage des services P2P après connexion réussie ---
            try:
                user_id = user_session.get('id') or user_session.get('user_id')
                employee_id = user_session.get('employee_id')
                role = user_session.get('role')

                if user_id and employee_id and role and not self.safe_mode:
                    # Création et démarrage du service de découverte
                    p2p_service = P2PDiscoveryService(user_id, employee_id, role)
                    p2p_service.start()
                    self.service_locator.register('p2p_service', p2p_service)
                    logger.info(f"[P2P] Service de découverte démarré pour {employee_id}.")

                    # Création et démarrage du service de transfert de fichiers
                    receive_dir = settings_service.get_setting("P2P", "receive_directory", "downloads/p2p")
                    p2p_file_service = P2PFileTransferService(receive_dir=receive_dir)
                    p2p_file_service.start_listening()
                    self.service_locator.register('p2p_file_service', p2p_file_service)
                    logger.info(f"[P2P] Service de transfert de fichiers démarré. Réception dans : {receive_dir}")
                else:
                    logger.warning("[P2P] Impossible de démarrer les services P2P : informations utilisateur manquantes ou mode sans échec actif.")

            except Exception as e:
                logger.error(f"[P2P] Échec du démarrage des services P2P : {e}", exc_info=True)
            
            # Notifier le contrôleur principal du succès de la connexion
            try:
                if hasattr(self.controller, 'on_login_success'):
                    self.controller.on_login_success(user_session)
            except Exception as e:
                logger.debug(f"[AUTH_HANDLER] Erreur dans callback on_login_success: {e}")

            # Gérer la transition des fenêtres
            self.windows.show_main_window()
            
            return user_session
        else:
            activity_svc.record_activity(0, "LOGIN_FAILED", f"Échec de connexion pour l'identifiant : {identifier}")
            return None

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Retourne les informations de l'utilisateur de la session en cours."""
        if self.session.is_active():
            return self.session.get_session_info()
        return None

    def get_staff_list(self) -> list:
        """
        Récupère la liste complète du personnel avec des informations enrichies.
        """
        try:
            users = self.service_locator.get('user_management_service').get_users_list()
            
            # Enrichir avec le log_level
            settings_svc = self.service_locator.get('settings_service')
            for user in users:
                log_level = settings_svc.get_setting('Employee', 'log_level', user['id'])
                user['log_level'] = log_level or 'Reduced' # Fallback

            return users
        except Exception as e:
            logger.error(f"[AUTH_HANDLER] Erreur lors de la récupération de la liste du personnel : {e}", exc_info=True)
            return []

    def add_user(self, payload: Dict[str, str]) -> bool:
        """Ajoute un nouvel utilisateur."""
        username = payload.get('username')
        password = payload.get('password')
        role = payload.get('role')
        email = payload.get('email')
        hire_date = payload.get('hire_date')
        
        operator_id = self.session.get_user_id() or 0
        success, _ = self.service_locator.get('user_management_service').add_user(username, password, role, email, operator_id, hire_date=hire_date)
        return success

    def update_user(self, payload: Dict[str, Any]) -> bool:
        """Met à jour un utilisateur existant."""
        user_id = payload.get('user_id')
        data_to_update = {k: v for k, v in payload.items() if k != 'user_id'}
        
        operator_id = self.session.get_user_id() or 0
        success, _ = self.service_locator.get('user_management_service').update_user(user_id, data_to_update, operator_id)
        return success

    def delete_user(self, payload: Dict[str, int]) -> bool:
        """Supprime un utilisateur."""
        user_id = payload.get('user_id')
        operator_id = self.session.get_user_id() or 0
        success, _ = self.service_locator.get('user_management_service').delete_user(user_id, operator_id)
        return success

    def unlock_wage(self, payload: Dict[str, int]) -> bool:
        """Déverrouille le champ de rémunération d'un utilisateur."""
        user_id = payload.get('user_id')
        operator_id = self.session.get_user_id() or 0
        success = self.service_locator.get('user_management_service').unlock_wage(user_id, operator_id)
        return success

    def reset_user_password(self, payload: Dict[str, int]) -> Optional[str]:
        """Réinitialise le mot de passe d'un utilisateur."""
        user_id = payload.get('user_id')
        operator_id = self.session.get_user_id() or 0
        temp_password, _ = self.service_locator.get('user_management_service').reset_user_password(user_id, operator_id)
        return temp_password

    def update_user_permissions(self, payload: Dict[str, Any]) -> bool:
        """Met à jour les permissions granulaires d'un utilisateur."""
        user_id = payload.get('user_id')
        permissions = payload.get('permissions')
        operator_id = self.session.get_user_id() or 0
        return self.service_locator.get('user_management_service').update_user_permissions(user_id, permissions, operator_id)

    def get_user_worksheets(self, payload: Dict[str, int]) -> List[Dict[str, Any]]:
        """
        Récupère les journaux d'audit formatés pour un utilisateur spécifique.
        Utilisé pour la fonctionnalité "Worksheets".
        """
        user_id = payload.get('user_id')
        if not user_id:
            return []

        logger.info(f"[AUTH_HANDLER] Récupération des worksheets pour l'utilisateur ID: {user_id}")
        try:
            # On réutilise le service d'activité pour obtenir les logs formatés
            session_logs = activity_svc.get_formatted_session_logs(user_id)
            return session_logs
        except Exception as e:
            logger.error(f"[AUTH_HANDLER] Erreur lors de la récupération des worksheets pour {user_id}: {e}", exc_info=True)
            return []

    def get_user_details(self, payload: Dict[str, int]) -> Optional[Dict[str, Any]]:
        """
        Récupère les détails d'un utilisateur, en déchiffrant les données sensibles.
        """
        user_id = payload.get('user_id')
        if not user_id:
            return None
        
        logger.info(f"Récupération des détails pour l'utilisateur ID: {user_id}")
        try:
            user_data = self.service_locator.get('user_service').get_user_by_id(user_id)
            if user_data and user_data.get('national_number'):
                user_data['national_number'] = EncryptionService.decrypt(user_data['national_number'])
            return user_data
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des détails pour {user_id}: {e}", exc_info=True)
            return None

    def log_sensitive_data_view(self, payload: Dict[str, int]) -> bool:
        """
        Enregistre dans le journal d'audit la consultation de données sensibles.
        """
        target_user_id = payload.get('target_user_id')
        operator_id = self.session.get_user_id()

        if not operator_id or not target_user_id:
            return False

        activity_svc.record_activity(
            user_id=operator_id,
            action="SENSITIVE_DATA_VIEW",
            details=f"Consultation des données RH de l'utilisateur ID: {target_user_id}",
            category="SECURITY"
        )
        return True
    
    def get_legal_info(self, country_code: str):
        """
        Récupère les informations légales (URL source) pour un code pays donné.
        """
        if not country_code:
            return {"success": False, "error": "Code pays non fourni."}
        
        # Utilise une instance de LegalInfoService
        legal_info_service = LegalInfoService()
        info = legal_info_service.get_info_for_country(country_code)
        if info:
            return {"success": True, "source_url": info.get("source_url"), "source_name": info.get("source_name")}
        else:
            return {"success": False, "error": "Aucune information trouvée pour ce pays."}

    def get_license_info(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Récupère et formate les informations de la licence pour affichage.
        """
        success, data = license_service.load_license()
        if not success:
            return {"success": False, "error": "Licence invalide ou introuvable."}

        return {
            "success": True,
            "licensee": data.get("licensee", "N/A"),
            "expires_at": data.get("expires_at", "N/A"),
            "seats": license_service.get_seat_info()
        }

    def delete_session_log(self, log_id: int) -> Dict[str, Any]:
        """
        Supprime une entrée spécifique de l'audit_trail.
        Requiert le rôle Admin.
        """
        if self.session.current_user_role != 'Admin':
            logger.warning(f"Tentative de suppression de log par un non-Admin: {self.session.current_username}")
            return {"success": False, "message": "Accès refusé. Seuls les administrateurs peuvent supprimer des logs."}
        
        try:
            success = db_mgr.delete_audit_trail_entry(log_id)
            return {"success": success, "message": "Entrée de log supprimée." if success else "Entrée de log introuvable ou erreur."}
        except Exception as e:
            logger.error(f"Erreur lors de la suppression de l'entrée de log ID {log_id}: {e}", exc_info=True)
            return {"success": False, "message": str(e)}