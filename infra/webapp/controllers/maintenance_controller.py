import logging
from typing import Optional, Any, Dict
from infra.webapp.controllers.base_controller import BaseController, require_permission
import infra.permission_service as permission_service
import core.conflict_service as conflict_mgr

logger = logging.getLogger(__name__)

class MaintenanceController(BaseController):
    """
    Contrôleur spécialisé pour les diagnostics, les tests et la maintenance des données.
    Extrait de AppController conformément à l'Objectif 68.
    """

    def __init__(self, service_locator: Any, ui_orchestrator: Any) -> None:
        super().__init__(service_locator, ui_orchestrator)
        self.last_conflict_partners = set()

    @require_permission(permission_service.RUN_SYSTEM_TESTS)
    def run_all_tests(self) -> None:
        """Exécute la suite complète de tests unitaires et d'intégration."""
        print("[DEBUG] MaintenanceController.run_all_tests() lancé.")
        logger.info("Démarrage de la suite de tests système.")
        self._ui_orchestrator.handle_run_all_tests()

    @require_permission(permission_service.ACCESS_SETTINGS)
    def download_admin_guide(self) -> None:
        """Génère et propose le téléchargement du guide de diagnostic technique."""
        print("[DEBUG] MaintenanceController.download_admin_guide() appelé.")
        logger.info("Génération du guide d'administration demandée.")
        self._ui_orchestrator.handle_download_admin_guide()

    def export_logs(self) -> None:
        """Exporte le journal d'audit applicatif."""
        print("[DEBUG] MaintenanceController.export_logs() appelé.")
        logger.info("Exportation des journaux d'audit.")
        self._ui_orchestrator.handle_export_logs()
        self.record_activity("MAINTENANCE_LOG_EXPORT", "Journaux d'audit exportés", "SYSTEM")

    def export_settings(self) -> None:
        """Exporte les paramètres de configuration (Backup)."""
        print("[DEBUG] MaintenanceController.export_settings() appelé.")
        logger.info("Exportation de la configuration utilisateur.")
        self._ui_orchestrator.handle_export_settings()

    def import_catalog(self) -> None:
        """Gère l'importation de masse des partenaires (CSV)."""
        print("[DEBUG] MaintenanceController.import_catalog() lancé.")
        logger.info("Début du flux d'importation du catalogue.")
        self._ui_orchestrator.handle_import()

    def export_catalog(self) -> None:
        """Exporte l'intégralité du catalogue des partenaires."""
        print("[DEBUG] MaintenanceController.export_catalog() lancé.")
        logger.info("Exportation globale du catalogue partenaires.")
        self._ui_orchestrator.handle_export()

    def generate_test_accounts(self) -> None:
        """Génère des comptes utilisateurs factices pour le développement/test."""
        print("[DEBUG] MaintenanceController.generate_test_accounts() appelé.")
        logger.warning("Génération de comptes de test en cours...")
        self._ui_orchestrator.dev_generate_test_accounts()
        self.record_activity("MAINTENANCE_GEN_TEST", "Comptes de test générés", "SECURITY")

    def purge_test_accounts(self) -> None:
        """Supprime tous les comptes marqués comme 'test' du système."""
        print("[DEBUG] MaintenanceController.purge_test_accounts() appelé.")
        logger.warning("Purge des comptes de test demandée.")
        self._ui_orchestrator.dev_purge_test_accounts()
        self.record_activity("MAINTENANCE_PURGE_TEST", "Comptes de test supprimés", "SECURITY")

    def sync_calendars(self) -> None:
        """Déclenche manuellement la synchronisation des calendriers externes."""
        print("[DEBUG] MaintenanceController.sync_calendars() appelé.")
        logger.info("Synchronisation manuelle des calendriers lancée.")
        self._ui_orchestrator.handle_sync_calendars()

    def get_connection_status(self) -> bool:
        """Retourne l'état actuel de la connexion réseau."""
        svc = self.get_service('connectivity_service')
        return svc.is_online() if svc else False

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Récupère un paramètre de configuration via le service dédié."""
        print(f"[DEBUG] MaintenanceController.get_setting() pour '{key}'.")
        import datas.settings_service as settings_mgr
        return settings_mgr.get_setting(key, default)

    def save_setting(self, key: str, value: Any) -> bool:
        """Sauvegarde un paramètre de configuration via le service dédié."""
        print(f"[DEBUG] MaintenanceController.save_setting() pour '{key}'.")
        import datas.settings_service as settings_mgr
        return settings_mgr.save_setting(key, value)

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Délègue le calcul des statistiques du tableau de bord."""
        svc = self.get_service('analytics_service')
        return svc.get_dashboard_stats() if svc else {}

    def routine_verification_conflits(self) -> None:
        """Méthode appelée périodiquement par le thread de synchronisation."""
        try:
            print("[DEBUG] MaintenanceController.routine_verification_conflits() exécuté.")
            calendar = self.get_service('calendar')
            if not calendar:
                return

            availabilities = calendar.get_all_availabilities()
            noms_actuels, count, _ = conflict_mgr.verifier_conflits_partenaires(availabilities)
            set_actuel = set(noms_actuels)

            nouveaux_conflits = set_actuel - self.last_conflict_partners
            if nouveaux_conflits:
                logger.info(f"Nouveaux conflits détectés : {len(nouveaux_conflits)}")
                self._ui_orchestrator.notify_conflicts(count, nouveaux_conflits)

            self.last_conflict_partners = set_actuel
        except Exception as e:
            logger.error(f"Erreur lors de la routine de diff des conflits : {e}", exc_info=True)