import logging
import os
import webbrowser
import sys
from typing import Dict, Any, Set, Optional, Union, List, Tuple
import json
import secrets
import string
import infra.activity_service as activity_mgr
import infra.permission_service as permission_service
from infra.webapp.controllers.base_controller import require_permission
from infra.service_locator import ServiceLocator
from infra.application_initializer import ApplicationInitializer
from infra.ui_orchestrator import UIOrchestrator
from infra.webapp.controllers.staff_controller import StaffController
from infra.webapp.controllers.tour_controller import TourController
from infra.webapp.controllers.partner_controller import PartnerController
from infra.webapp.controllers.maintenance_controller import MaintenanceController

logger = logging.getLogger(__name__)

class AppController:
    # ... (autres attributs) c
    """
    Contrôleur d'orchestration pour TATBooker.
    Centralise l'initialisation des services, le cycle de vie de l'application
    et l'arbitrage des alertes critiques.
    """
    def __init__(self, root: Optional[Any] = None, service_locator: Optional[ServiceLocator] = None) -> None:
        self.root: Optional[Any] = root
        
        # Injection du ServiceLocator (Objectif 54 - Architecture Lean)
        self.service_locator = service_locator or ServiceLocator()
        
        print("[DEBUG] app_controller: Initialisation de l'AppController.")
        self.ui: Any = None  # Référence générique à l'UI active

        # Enregistrement des services (Architecture Lean)
        self._register_core_services()

        self.initializer = ApplicationInitializer(self)
        self.root_dir = self.initializer.determine_root_dir()

        # Services système requis par l'initializer (via attributs) et le locator
        from infra.system_service import SystemService
        from core.geo_logic_service import GeoLogicService
        from infra.test_runner_service import TestRunnerService

        self._system_service = SystemService(self.root_dir, ui=self.ui)
        self._geo_logic_service = GeoLogicService(ui=self.ui)
        self._test_runner_service = TestRunnerService(self.root_dir)

        self.service_locator.register('system_service', self._system_service)
        self.service_locator.register('geo_logic_service', self._geo_logic_service)
        self.service_locator.register('test_runner', self._test_runner_service)

        self.ui_orchestrator = UIOrchestrator(self.service_locator, self.ui)

        # Injection des sous-contrôleurs (Objectif 68)
        self.staff = StaffController(self.service_locator, self.ui_orchestrator)
        self.tour_ctrl = TourController(self.service_locator, self.ui_orchestrator)
        self.partner_ctrl = PartnerController(self.service_locator, self.ui_orchestrator)
        self.maintenance = MaintenanceController(self.service_locator, self.ui_orchestrator)

    def _register_core_services(self) -> None:
        """Initialise et enregistre les services fondamentaux dans le locator."""
        print("[DEBUG] app_controller: Enregistrement des services core dans le locator.")
        from core.user_service import UserService
        from core.sync_service import SyncService
        from core.billing_service import BillingService
        from core.analytics_service import AnalyticsService
        from infra.connectivity_service import ConnectivityService
        from infra.admin_backdoor_service import AdminBackdoorService
        from infra.debug_console_service import DebugConsoleService
        from infra.dev_tools_service import DevToolsService
        from infra.ui_service import UIService
        from core.tour_service import TourManager
        from datas.calendar_service import CalendarManager
        from core.tour_service import TourService
        from datas.partner_action_service import PartnerActionService
        from datas.data_management_service import DataManagementService
        from core.user_management_service import UserManagementService
        from core.contract_service import ContractService
        import datas.settings_service as settings_svc

        # Infrastructure & Tools
        self.service_locator.register('settings_service', settings_svc)
        self.service_locator.register('backdoor', AdminBackdoorService())
        self.service_locator.register('debug_console', DebugConsoleService())
        self.service_locator.register('data_management', DataManagementService())
        self.service_locator.register('dev_tools', DevToolsService())
        self.service_locator.register('connectivity_service', ConnectivityService(callback=self._handle_connectivity_change))
        self.service_locator.register('ui_service', UIService(self.service_locator))
        
        # Business Logic
        self.service_locator.register('user_service', UserService(self.service_locator))
        self.service_locator.register('sync_service', SyncService())
        self.service_locator.register('billing_service', BillingService(self.service_locator))
        self.service_locator.register('analytics_service', AnalyticsService())
        self.service_locator.register('tour', TourManager())
        self.service_locator.register('calendar', CalendarManager())
        self.service_locator.register('tour_manager_legacy', TourManager()) # Ancien service
        self.service_locator.register('tour_service', TourService()) # Nouveau service
        self.service_locator.register('partner_action_service', PartnerActionService())
        self.service_locator.register('user_management_service', UserManagementService(self.service_locator))
        self.service_locator.register('contract', ContractService())

    @property
    def is_dev_mode(self) -> bool:
        """Retourne True si l'application tourne en environnement de développement."""
        return not getattr(sys, 'frozen', False)

    def start(self) -> None:
        """Lance le processus d'initialisation et démarre l'application."""
        self.initializer.startup()

    def get_all_partners(self) -> List[Dict[str, Any]]:
        """Récupère tous les partenaires."""
        return self.partner_ctrl.get_all()

    def get_current_tour_state(self) -> Dict[str, Any]:
        """Récupère l'état actuel du tour depuis le TourManager."""
        return self.tour_ctrl.get_current_state()
    
    def process_tour_selection(self, item_id: str) -> Dict[str, Any]:
        return self.tour_ctrl.process_selection(item_id)

    def check_conflicts(self, availabilities: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        return self.tour_ctrl.check_conflicts(availabilities)

    def request_negotiation(self, partner_id: int, current_price: float, mode: str, value: float) -> Dict[str, Any]:
        return self.tour_ctrl.request_negotiation(partner_id, current_price, mode, value)

    def get_tour_preview(self, tour_state_from_js: Dict[str, Any]) -> Dict[str, Any]:
        return self.tour_ctrl.get_preview(tour_state_from_js)

    def finalize_tour_and_invoice(self, tour_data: Dict[str, Any], pdf_output_path: str, html_content: Optional[str] = None) -> Tuple[bool, Optional[str]]:
        # 1. Calculer le prix total via le BillingService
        billing_service = self.service_locator.get('billing_service')
        total_price = billing_service.calculate_tour_price(tour_data)
        tour_data['total_price'] = total_price

        # 1. Sauvegarder le tour en base de données via le TourService
        tour_service = self.service_locator.get('tour_service')
        tour_data['html_content'] = html_content # S'assurer que le contenu HTML est dans les données
        success_db, tour_id = tour_service.save_finalized_tour(tour_data)
        # 3. Générer la facture PDF
        return self.tour_ctrl.finalize_and_invoice(tour_data, pdf_output_path, html_content)

    def get_connection_status(self) -> bool:
        return self.maintenance.get_connection_status()
    
    def _handle_connectivity_change(self, is_online: bool) -> None:
        self.ui_orchestrator.handle_connectivity_change(is_online)

    @require_permission(permission_service.DELETE_PARTNER)
    def handle_bulk_delete(self, partner_names: List[str]) -> None:
        self.partner_ctrl.bulk_delete(partner_names)

    @require_permission(permission_service.DELETE_PARTNER)
    def _undo_bulk_delete(self, partner_names: List[str]) -> None:
        self.partner_ctrl.undo_bulk_delete(partner_names)

    def handle_bulk_export(self, partner_names: List[str]) -> None:
        self.partner_ctrl.bulk_export(partner_names)

    @require_permission(permission_service.BULK_CHANGE_TYPE)
    def handle_bulk_type_change(self, partner_names: List[str], new_type: str) -> None:
        self.partner_ctrl.bulk_type_change(partner_names, new_type)

    def handle_import(self) -> None:
        self.maintenance.import_catalog()

    def handle_export(self) -> None:
        self.maintenance.export_catalog()

    def handle_export_logs(self) -> None:
        self.maintenance.export_logs()

    def handle_export_settings(self) -> None:
        self.maintenance.export_settings()

    def handle_multi_search(self, partner_name: str) -> None:
        self.partner_ctrl.multi_search(partner_name)

    @require_permission(permission_service.ACCESS_SETTINGS)
    def handle_download_admin_guide(self) -> None:
        self.maintenance.download_admin_guide()

    def handle_sync_calendars(self) -> None:
        self.maintenance.sync_calendars()

    @require_permission(permission_service.RUN_SYSTEM_TESTS)
    def handle_run_all_tests(self) -> None:
        self.maintenance.run_all_tests()

    @require_permission(permission_service.ACCESS_STAFF)
    def handle_staff_view(self) -> None:
        self.ui_orchestrator.navigate_to_staff_tab()

    @require_permission(permission_service.ACCESS_STAFF)
    def get_users_list(self) -> List[Dict[str, Any]]:
        return self.staff.get_users_list()
    
    @require_permission(permission_service.ACCESS_STAFF)
    def get_all_users(self) -> list:
        return self.staff.get_all_users()

    @require_permission(permission_service.MANAGE_TEAM)
    def update_user_permissions(self, user_id: int, perms_dict: dict) -> bool:
        return self.staff.update_permissions(user_id, perms_dict)

    @require_permission(permission_service.MANAGE_TEAM)
    def delete_user(self, user_id: int) -> bool:
        return self.staff.delete_user(user_id)

    @require_permission(permission_service.MANAGE_TEAM)
    def add_user(self, user_data:dict) -> bool:
        return self.staff.add_user(user_data)

    @require_permission(permission_service.MANAGE_TEAM)
    def update_user(self, user_id: int, role: str, email: str) -> bool:
        return self.staff.update_user(user_id, role, email)

    @require_permission(permission_service.MANAGE_TEAM)
    def reset_user_password(self, user_id: int) -> Optional[str]:
        return self.staff.reset_password(user_id)

    def on_login_success(self, session: Dict[str, Any]) -> None:
        self.staff.on_login_success(session)

    def dev_generate_test_accounts(self) -> None:
        self.maintenance.generate_test_accounts()

    def dev_purge_test_accounts(self) -> None:
        self.maintenance.purge_test_accounts()

    def toggle_sudo_mode(self, target_user_id: int = None) -> bool:
        return self.staff.toggle_sudo_mode(target_user_id)

    def activate_sudo(self, username: str) -> None:
        self.staff.activate_sudo(username)

    def exit_sudo(self) -> None:
        self.staff.toggle_sudo_mode() # Utilise le toggle existant sans ID

    def handle_critical_error(self, context: str, error: Union[Exception, str]) -> None:
        self.initializer.handle_critical_error(context, error)

    def switch_to_tab(self, tab_name: str) -> None:
        self.ui_orchestrator.switch_to_tab(tab_name)
        
    def handle_map_selection(self, partner_name: str) -> None:
        self.partner_ctrl.map_selection(partner_name)
    
    def handle_map_import(self, partner_name: str) -> None:
        self.partner_ctrl.map_import(partner_name)
        
    def routine_verification_conflits(self):
        self.maintenance.routine_verification_conflits()

    def get_setting(self, key: str, default: Any = None) -> Any:
        return self.maintenance.get_setting(key, default)

    def save_setting(self, key: str, value: Any) -> bool:
        return self.maintenance.save_setting(key, value)

    def get_dashboard_stats(self) -> Dict[str, Any]:
        return self.maintenance.get_dashboard_stats()
    