import logging
import os
import webbrowser
from typing import Any, List, Dict, Optional, Tuple, Set

import datas.settings_service as settings_mgr
import infra.permission_service as permission_service

logger = logging.getLogger(__name__)

class UIOrchestrator:
    """
    Service responsable de l'orchestration des interactions avec l'interface utilisateur.
    Centralise les méthodes liées à l'affichage, aux dialogues et aux notifications,
    ainsi que la logique métier qui déclenche ces interactions UI.
    """
    def __init__(self, service_locator: Any, ui_delegate: Any) -> None:
        self.service_locator = service_locator
        self.ui = ui_delegate # La référence concrète à l'interface utilisateur (Tkinter, Webview, etc.)
        print("[DEBUG] ui_orchestrator: Initialisation de l'UIOrchestrator.")

    # --- Méthodes utilitaires pour l'interaction UI ---
    def _show_feedback(self, title: str, message: str, level: str) -> None:
        """Affiche un retour d'information à l'utilisateur via l'UI."""
        if self.ui:
            self.ui.run_on_main_thread(self.ui.show_feedback, title, message, level)

    def _show_toast(self, message: str, level: str) -> None:
        """Affiche une notification éphémère via l'UI."""
        if self.ui:
            self.ui.run_on_main_thread(self.ui.show_toast, message, level)

    def _ask_save_as_file(self, title: str, initial_file: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sauvegarde de fichier via l'UI."""
        if self.ui:
            return self.ui.ask_save_as_file(title=title, initial_file=initial_file, file_types=file_types)
        return None

    def _select_file(self, title: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sélection de fichier via l'UI."""
        if self.ui:
            return self.ui.ask_open_file(title=title, file_types=file_types)
        return None

    def _update_network_activity_count(self, delta: int) -> None:
        """Met à jour le compteur d'activité réseau via l'UI."""
        if self.ui:
            self.ui.run_on_main_thread(self.ui._update_network_activity_count, delta)

    def _refresh_app_data(self) -> None:
        """Déclenche un rafraîchissement global des données et de l'UI."""
        sync_svc = self.service_locator.get('sync_service')
        sync_svc.refresh_app_data(self.ui)

    # --- Méthodes de gestion des événements UI et de l'orchestration ---

    def handle_connectivity_change(self, is_online: bool) -> None:
        """Gère le changement d'état réseau et met à jour l'indicateur UI."""
        print(f"[DEBUG] ui_orchestrator: Signal réseau -> {'ONLINE' if is_online else 'OFFLINE'}.")
        logger.info(f"Signal réseau reçu : {'ONLINE' if is_online else 'OFFLINE'}")
        if self.ui:
            self.ui.run_on_main_thread(self.ui.update_network_indicator, is_online)

    def handle_bulk_delete_ui_feedback(self, partner_names: List[str], success: bool) -> None:
        """Fournit un feedback UI après une suppression groupée."""
        count = len(partner_names)
        print(f"[DEBUG] ui_orchestrator: Feedback suppression groupée ({count} partenaires, Succès: {success}).")
        if success:
            self._refresh_app_data()
            self._show_toast(f"{count} partenaires supprimés.", "SUCCESS")
        else:
            self._show_feedback("Erreur", "La suppression groupée a échoué.", "ERROR")

    def undo_bulk_delete_ui_feedback(self, partner_names: List[str], success: bool) -> None:
        """Fournit un feedback UI après une annulation de suppression groupée."""
        print(f"[DEBUG] ui_orchestrator: Feedback Undo suppression groupée (Succès: {success}).")
        if success:
            self._refresh_app_data()
            self._show_feedback("Undo", f"{len(partner_names)} partenaires restaurés.", "SUCCESS")

    def handle_bulk_export_ui_feedback(self, partner_names: List[str], success: bool) -> None:
        """Fournit un feedback UI après une exportation groupée."""
        print(f"[DEBUG] ui_orchestrator: Feedback export groupé (Succès: {success}).")
        if success:
            self._show_feedback("Export", f"{len(partner_names)} partenaires exportés.", "SUCCESS")
        else:
            self._show_feedback("Export", "Échec de l'exportation groupée.", "ERROR")

    def handle_bulk_type_change_ui_feedback(self, partner_names: List[str], success: bool) -> None:
        """Fournit un feedback UI après un changement de type groupé."""
        print(f"[DEBUG] ui_orchestrator: Feedback changement de type groupé (Succès: {success}).")
        if success:
            self._refresh_app_data()
            self._show_toast(f"Type changé pour {len(partner_names)} partenaires.", "SUCCESS")
        else:
            self._show_toast("Échec du changement de type groupé.", "ERROR")

    def handle_import(self) -> None:
        """Gère le flux d'importation CSV et le feedback UI."""
        print("[DEBUG] ui_orchestrator: Déclenchement du flux d'importation CSV.")
        if not self.ui: return
        filename = self._select_file(
            "Sélectionner un fichier de données",
            [("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")]
        )

        if not filename: return
        print(f"[DEBUG] ui_orchestrator: Fichier sélectionné : {filename}.")

        user_id = getattr(self.ui, 'current_user_id', 0)
        try:
            dm_svc = self.service_locator.get('data_management_service')
            success, report, success_count = dm_svc.import_partners_from_csv(filename, user_id)
            self._refresh_app_data()
            
            level = "SUCCESS" if success else "WARNING"
            self._show_feedback("Import", report, level)
        except Exception as e:
            print(f"[ERROR] ui_orchestrator: Échec de l'importation : {e}.")
            self._show_feedback("Erreur Import", str(e), "ERROR")

    def handle_export(self) -> None:
        """Gère l'exportation du catalogue des partenaires et le feedback UI."""
        # Permission check is handled by AppController decorator
        if not self.ui: return
            
        user_id = getattr(self.ui, 'current_user_id', 0)
        print("[DEBUG] ui_orchestrator: Demande d'exportation du catalogue.")
        path = self._ask_save_as_file("Exporter le catalogue", "catalogue.json", [("JSON", "*.json")])
        if path:
            dm_svc = self.service_locator.get('data_management_service')
            if dm_svc.export_catalog(path, user_id):
                self._show_feedback("Export", "Catalogue exporté avec succès.", "SUCCESS")
            else:
                print("[ERROR] ui_orchestrator: Échec de l'exportation du catalogue.")
                self._show_feedback("Export", "Échec de l'exportation du catalogue.", "ERROR")

    def handle_export_logs(self) -> None:
        """Gère l'exportation du journal d'audit et le feedback UI."""
        # Permission check is handled by AppController decorator
        if not self.ui: return
            
        user_id = getattr(self.ui, 'current_user_id', 0)
        print("[DEBUG] ui_orchestrator: Demande d'exportation des logs d'audit.")
        path = self._ask_save_as_file("Exporter le journal d'audit", "audit_log.csv", [("Fichiers CSV", "*.csv")])
        if path:
            dm_svc = self.service_locator.get('data_management_service')
            if dm_svc.export_audit_logs(path, user_id):
                self._show_feedback("Export Journal", "Journal d'audit exporté.", "SUCCESS")
            else:
                print("[ERROR] ui_orchestrator: Échec de l'exportation des logs.")
                self._show_feedback("Export Journal", "Erreur lors de l'exportation.", "ERROR")

    def handle_export_settings(self) -> None:
        """Gère l'exportation des paramètres (Backup) et le feedback UI."""
        # Permission check is handled by AppController decorator
        if not self.ui: return
            
        user_id = getattr(self.ui, 'current_user_id', 0)
        print("[DEBUG] ui_orchestrator: Demande d'exportation des paramètres.")
        path = self._ask_save_as_file("Sauvegarder les paramètres", "settings_backup.json", [("JSON", "*.json")])
        if path:
            dm_svc = self.service_locator.get('data_management_service')
            if dm_svc.export_settings_backup(path, user_id):
                self._show_feedback("Backup", "Paramètres sauvegardés avec succès.", "SUCCESS")
            else:
                print("[ERROR] ui_orchestrator: Échec de l'exportation des paramètres.")
                self._show_feedback("Backup", "Échec de la sauvegarde.", "ERROR")

    def handle_multi_search(self, partner_name: str) -> None:
        """Ouvre une recherche combinée Google + Bing pour le partenaire sélectionné et fournit un feedback UI."""
        if not partner_name or partner_name.strip() == "":
            print("[DEBUG] ui_orchestrator: Tentative de multi-search sans nom.")
            self._show_feedback("Recherche", "Veuillez saisir un nom de partenaire pour lancer la recherche.", "WARNING")
            return
        
        query = partner_name.replace(" ", "+")
        google_url = f"https://www.google.com/search?q={query}"
        bing_url = f"https://www.bing.com/search?q={query}"
        
        webbrowser.open(google_url)
        webbrowser.open(bing_url)
        
        self._show_feedback("Multi-Search", f"Recherche Google & Bing lancée pour : {partner_name}", "INFO")

    def handle_download_admin_guide(self) -> None:
        """Gère la génération et le téléchargement du guide de diagnostic et le feedback UI."""
        # Permission check is handled by AppController decorator
        if not self.ui: return
        print("[DEBUG] ui_orchestrator: Demande de téléchargement du guide admin.")
            
        path = self._ask_save_as_file("Télécharger le guide", "GUIDE_DIAGNOSTIC_ADMIN.md", [("Markdown", "*.md")])
        if path:
            content = self.service_locator.get('debug_service').get_admin_guide_content()
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f"[DEBUG] ui_orchestrator: Guide exporté vers {path}.")
                self._show_feedback("Guide", "Guide de diagnostic exporté avec succès", "SUCCESS")
            except Exception as e:
                logger.error(f"Erreur export guide admin : {e}")
                self._show_feedback("Erreur", "Échec de l'export du guide", "ERROR")

    def handle_sync_calendars(self) -> None:
        """Déclenche la synchronisation manuelle et gère le feedback UI."""
        print("[DEBUG] ui_orchestrator: Demande de synchronisation manuelle des calendriers.")
        if not self.ui: return
        if settings_mgr.get_setting("Company", "offline_mode") == "True":
            self._show_feedback("Mode Hors Ligne", "Désactivé en mode hors ligne.", "WARNING")
            return

        self.service_locator.get('calendar').start_manual_sync_async(
            on_start=lambda: self._update_network_activity_count(1),
            on_success=lambda m: self._show_feedback("Synchro", m, "SUCCESS"),
            on_error=lambda m: self._show_feedback("Erreur", m, "ERROR"),
            on_finish=lambda: (self._refresh_app_data(), self._update_network_activity_count(-1))
        )

    def handle_run_all_tests(self) -> None:
        """Exécute la suite de tests unitaires et gère le feedback UI."""
        # Permission check is handled by AppController decorator
        print("[DEBUG] ui_orchestrator: Déclenchement de la suite de tests.")
        if not self.ui: return
        self.service_locator.get('test_runner').run_all_tests_async(self.ui)

    def navigate_to_staff_tab(self) -> None:
        """Bascule vers l'onglet Staff."""
        # Permission check is handled by AppController decorator
        print("[DEBUG] ui_orchestrator: Navigation vers l'onglet Staff.")
        if not self.ui: return
        self.switch_to_tab("StaffTab")

    def switch_to_tab(self, tab_name: str) -> None:
        """Bascule l'interface vers un onglet spécifique via le UIService."""
        if self.ui:
            print(f"[DEBUG] ui_orchestrator: Basculement vers l'onglet '{tab_name}'.")
            self.service_locator.get('ui_service').navigate_to_tab(self.ui, tab_name)

    def dev_generate_test_accounts(self) -> None:
        """Génère les comptes de test et fournit un feedback UI."""
        if not self.ui: return
        print("[DEBUG] ui_orchestrator: Génération de comptes de test (DevTools).")
        try:
            count = self.service_locator.get('dev_tools_service').generate_test_accounts()
            self._show_feedback("Dev Tools", f"{count} comptes de test générés.", "SUCCESS")
            self._refresh_app_data()
        except Exception:
            print("[ERROR] ui_orchestrator: Échec de la génération des comptes.")
            self._show_feedback("Dev Tools", "Erreur lors de la génération des comptes.", "ERROR")

    def dev_purge_test_accounts(self) -> None:
        """Purge tous les comptes marqués comme 'test' et fournit un feedback UI."""
        if not self.ui: return
        print("[DEBUG] ui_orchestrator: Purge des comptes de test (DevTools).")
        try:
            if self.service_locator.get('dev_tools_service').purge_test_accounts():
                self._show_feedback("Dev Tools", "Comptes de test purgés.", "SUCCESS")
                self._refresh_app_data()
        except Exception:
            print("[ERROR] ui_orchestrator: Échec de la purge des comptes.")
            self._show_feedback("Dev Tools", "Erreur lors de la purge des comptes.", "ERROR")

    def notify_conflicts(self, new_conflicts_count: int, new_conflicts_list: Set[str]) -> None:
        """Affiche une notification UI en cas de nouveaux conflits détectés."""
        print(f"[DEBUG] ui_orchestrator: Notification de conflits ({new_conflicts_count} détectés).")
        if new_conflicts_count > 0:
            if self.ui:
                self._show_toast(f"⚠️ Conflits détectés pour {new_conflicts_count} partenaire(s)", "WARNING")
            logger.info(f"Nouveaux conflits détectés pour : {new_conflicts_list}")

    # --- Méthodes de gestion des utilisateurs (façade vers UserManagementService) ---

    def get_users_list(self) -> List[Dict[str, Any]]:
        """Récupère la liste des utilisateurs pour alimenter l'onglet Staff."""
        return self.service_locator.get('user_management_service').get_users_list()

    def update_user_permissions(self, user_id: int, perms_dict: dict) -> bool:
        """Expose la mise à jour des permissions granulaires au WebApi."""
        operator_id = getattr(self.ui, 'current_user_id', 0)
        return self.service_locator.get('user_management_service').update_user_permissions(user_id, perms_dict, operator_id)

    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur de la base de données après vérification."""
        operator_id = getattr(self.ui, 'current_user_id', 0)
        success, msg = self.service_locator.get('user_management_service').delete_user(user_id, operator_id)
        if not success:
            self._show_feedback("Erreur", msg, "ERROR")
        return success

    def add_user(self, username, password, role, email) -> bool:
        """Ajoute un nouvel utilisateur avec hachage sécurisé du mot de passe."""
        operator_id = getattr(self.ui, 'current_user_id', 0)
        success, msg = self.service_locator.get('user_management_service').add_user(username, password, role, email, operator_id)
        if not success:
            self._show_feedback("Erreur", msg, "ERROR")
        return success

    def update_user(self, user_id: int, role: str, email: str) -> bool:
        """Met à jour le rôle et l'email d'un utilisateur existant."""
        operator_id = getattr(self.ui, 'current_user_id', 0)
        success, msg = self.service_locator.get('user_management_service').update_user(user_id, role, email, operator_id)
        if not success:
            self._show_feedback("Erreur", msg, "ERROR")
        return success

    def reset_user_password(self, user_id: int) -> Optional[str]:
        """Génère un nouveau mot de passe temporaire pour un utilisateur."""
        operator_id = getattr(self.ui, 'current_user_id', 0)
        temp_password, msg = self.service_locator.get('user_management_service').reset_user_password(user_id, operator_id)
        if not temp_password:
            self._show_feedback("Erreur", msg, "ERROR")
        return temp_password

    def request_forgot_password(self, username: str) -> Dict[str, Any]:
        """Gère la demande de 'Mot de passe oublié' depuis le Splashscreen."""
        return self.service_locator.get('user_management_service').request_forgot_password(username)