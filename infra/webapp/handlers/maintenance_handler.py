import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

class MaintenanceHandler:
    """
    Handler spécialisé pour les opérations système, diagnostics et maintenance.
    Assure la liaison entre le frontend et le MaintenanceController.
    """
    def __init__(self, session_manager, ui_delegate):
        self._session = session_manager
        self._ui = ui_delegate
        self._controller = None
        print("[DEBUG] maintenance_handler: Initialisation du handler de maintenance.")

    def get_connection_status(self) -> bool:
        """Vérifie l'état de la connexion réseau."""
        print("[DEBUG] maintenance_handler: Appel de get_connection_status.")
        return self._controller.get_connection_status() if self._controller else False

    def run_all_tests(self):
        """Exécute la suite complète de tests unitaires et d'intégration."""
        print("[DEBUG] maintenance_handler: Appel de run_all_tests.")
        if self._controller:
            self._controller.handle_run_all_tests()

    def download_admin_guide(self):
        """Déclenche la génération et le téléchargement du guide technique."""
        print("[DEBUG] maintenance_handler: Appel de download_admin_guide.")
        if self._controller:
            self._controller.handle_download_admin_guide()

    def export_logs(self):
        """Exporte les journaux d'audit applicatif."""
        print("[DEBUG] maintenance_handler: Appel de export_logs.")
        if self._controller:
            self._controller.handle_export_logs()

    def export_settings(self):
        """Exporte une sauvegarde des paramètres de configuration."""
        print("[DEBUG] maintenance_handler: Appel de export_settings.")
        if self._controller:
            self._controller.handle_export_settings()

    def import_catalog(self):
        """Gère l'importation massive des partenaires via CSV."""
        print("[DEBUG] maintenance_handler: Appel de import_catalog.")
        if self._controller:
            self._controller.handle_import()

    def export_catalog(self):
        """Exporte l'intégralité du catalogue partenaire en JSON."""
        print("[DEBUG] maintenance_handler: Appel de export_catalog.")
        if self._controller:
            self._controller.handle_export()

    def generate_test_accounts(self):
        """Génère des comptes de test pour le développement."""
        print("[DEBUG] maintenance_handler: Appel de generate_test_accounts.")
        if self._controller:
            self._controller.dev_generate_test_accounts()

    def purge_test_accounts(self):
        """Supprime tous les comptes de test du système."""
        print("[DEBUG] maintenance_handler: Appel de purge_test_accounts.")
        if self._controller:
            self._controller.dev_purge_test_accounts()

    def sync_calendars(self):
        """Déclenche manuellement la synchronisation des calendriers externes."""
        print("[DEBUG] maintenance_handler: Appel de sync_calendars.")
        if self._controller:
            self._controller.handle_sync_calendars()