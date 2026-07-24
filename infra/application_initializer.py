import logging
import os
import sys
from pathlib import Path
from typing import Any, Union

import datas.database_manager as db_mgr
import datas.settings_service as settings_mgr
from infra.security_service import SecurityService
import infra.login_service as login_svc
from infra.debug_console_service import DebugConsoleService

from core.notification_service import NotificationService
from core.session_state_service import SessionStateService
from core.file_service import FileService

logger = logging.getLogger(__name__)

class ApplicationInitializer:
    """
    Service responsable du cycle de vie initial de l'application.
    Gère la détection de l'environnement, l'enregistrement des services et le bootstrapping.
    """
    def __init__(self, controller: Any) -> None:
        self.controller = controller

    def determine_root_dir(self) -> str:
        """Calcule le chemin racine selon l'environnement d'exécution."""
        env_root = os.getenv('TATBOOKER_ROOT')
        if env_root:
            return env_root
        elif getattr(sys, 'frozen', False):
            # Mode exécutable (PyInstaller)
            return os.path.dirname(sys.executable)
        else:
            # Mode développement
            return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def initialize_core(self) -> bool:
        """Initialise les moteurs de données et les services métier sans interface."""
        print("[DEBUG] application_initializer: Initialisation des services métier (UI-Agnostic)...")
        logger.info("Initialisation du coeur applicatif TATBooker (UI-Agnostic).")

        sys_svc = self.controller.service_locator.get('system_service')
        sys_svc.set_ui_delegate(self.controller.ui)

        # Vérification d'intégrité .env (Objectif 18)
        if not sys_svc.verify_environment_integrity():
            print("[ERROR] application_initializer: Échec d'intégrité .env détecté.")
            logger.critical("Arrêt de l'initialisation : Fichier .env corrompu ou absent.")
            return False

        try:
            # 1. Initialiser la base de données AVANT tout
            sys_svc.initialize_system_configs()
            db_mgr.initialize_db()
            settings_mgr.initialize_default_user()
            
            # 2. Enregistrement des services d'infrastructure internes (après DB)
            self._register_infra_services()
            
            # 4. Démarrage de la surveillance réseau
            self.controller.service_locator.get('connectivity_service').start()
            
            self._verify_required_services()

            # 5. Vérifications finales et orchestration géo-logic
            sys_svc.check_certificate_validity()
            sys_svc.perform_startup_checks()
            
            geo_svc = self.controller.service_locator.get('geo_logic_service')
            geo_svc.set_ui_delegate(self.controller.ui)
            geo_svc.ensure_localities_defined()
            geo_svc.detect_geo_location()

            print("[DEBUG] application_initializer: Coeur applicatif prêt.")
            return True
        except Exception as e:
            print(f"[ERROR] application_initializer: Erreur fatale d'initialisation core : {e}")
            logger.critical(f"Échec fatal de l'initialisation core : {e}", exc_info=True)
            return False

    def _register_infra_services(self) -> None:
        """Enregistre les services d'infrastructure internes dans le ServiceLocator."""
        debug_service = DebugConsoleService()
        self.controller.service_locator.register('debug_service', debug_service)

        notification_service = NotificationService(self.controller.service_locator)
        self.controller.service_locator.register('notification_service', notification_service)

        session_state_service = SessionStateService(self.controller.service_locator)
        self.controller.service_locator.register('session_state_service', session_state_service)
        
        file_service = FileService(self.controller.ui, Path(self.controller.root_dir))
        self.controller.service_locator.register('file_service', file_service)

    def _verify_required_services(self) -> None:
        """Vérifie que tous les services nécessaires sont présents dans le locator."""
        required = [
            'tour', 'calendar', 'contract', 'debug_service', 'system_service', 
            'connectivity_service', 'partner_action_service', 'sync_service', 
            'user_service', 'test_runner', 'ui_service', 'billing_service', 'user_management_service', 
            'notification_service', 'session_state_service'
        ]
        for s in required:
            try:
                self.controller.service_locator.get(s)
            except ValueError:
                logger.warning(f"[CORE] Service '{s}' manquant dans le ServiceLocator au démarrage.")

    def startup(self) -> None:
        """Bootstraps l'application."""
        logger.info("Démarrage de TATBooker.")

        if not SecurityService.verify_integrity():
            self.handle_critical_error("Sécurité", "Le fichier .env est corrompu ou manquant.")
            return

        try:
            if not self.initialize_core():
                raise RuntimeError("L'initialisation des services fondamentaux a échoué.")

            # En mode webapp, l'écran de login est géré par le frontend HTML
            # On ne fait rien ici, le splashscreen JS prendra le relais
            logger.info("Initialisation terminée. Interface web prête.")
        except Exception as e:
            self.handle_critical_error("Initialisation", e)

    def handle_emergency(self, context: str, error: Union[Exception, str]) -> None:
        """Gère les aspects techniques d'une erreur critique via le SystemService."""
        sys_svc = self.controller.service_locator.get('system_service')
        sys_svc.handle_emergency(context, error)

        if self.controller.ui:
            msg = f"Une erreur critique est survenue ({context}).\nLe système de secours a été activé."
            self.controller.ui.run_on_main_thread(self.controller.ui.show_feedback, "Alerte Système Critique", msg, "ERROR")

    def handle_critical_error(self, context: str, error: Union[Exception, str]) -> None:
        """Alias pour la gestion d'urgence."""
        self.handle_emergency(context, error)