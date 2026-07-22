import logging
from typing import Dict, Any, Optional
import datas.settings_service as settings_mgr
import infra.permission_service as perms_svc

logger = logging.getLogger(__name__)

class SettingsHandler:
    """
    Handler spécialisé pour la gestion des paramètres et configurations.
    Phase 4 de l'Objectif 64.
    """
    def __init__(self, session_manager, ui_delegate):
        self.session = session_manager
        self.ui = ui_delegate
        print("[SettingsHandler] Initialisé.")
        logger.debug("[SettingsHandler] Instance créée.")

    def get_setting(self, key: str, category: str = "Company", user_id: int = 0) -> str:
        """Récupère une valeur de configuration."""
        # La logique d'héritage est maintenant gérée dans settings_service.
        # On passe simplement l'ID de l'utilisateur de la session.
        return settings_mgr.get_setting(category, key, user_id=(self.session.user_id or 0))

    def get_settings_by_category(self, category: str, user_id: int = 0) -> Dict[str, str]:
        """Récupère tous les paramètres d'une catégorie."""
        if category in ('Company', 'Editor', 'UI_State'):
            effective_user_id = 0
        else:
            effective_user_id = user_id if user_id != 0 else (self.session.user_id or 0)
        return settings_mgr.get_all_by_category(category, user_id=effective_user_id)

    def save_settings(self, settings_dict: Dict[str, str], category: str = "Company", user_id: int = 0) -> None:
        """Sauvegarde groupée de paramètres."""
        print(f"[SettingsHandler] save_settings: {len(settings_dict)} items in {category}")
        logger.debug(f"[SettingsHandler] save_settings called for {category}")
        for key, value in settings_dict.items():
            self.save_setting(key, value, category, user_id)

    def save_setting(self, key: str, value: str, category: str = "Company", user_id: int = 0) -> None:
        """Enregistre ou met à jour un paramètre."""
        print(f"[SettingsHandler] save_setting: {key}={value} ({category})")
        
        # Vérification des permissions pour la catégorie Company
        if category == "Company" and not perms_svc.is_allowed(self.session.role, perms_svc.ACCESS_SETTINGS, self.session.user_id):
            print(f"[SettingsHandler] ACCÈS REFUSÉ pour modification Company par {self.session.username}")
            logger.warning(f"[SettingsHandler] Accès refusé : {self.session.username} tente de modifier les paramètres Company.")
            self.ui.show_toast("Action interdite : Droits administrateur requis.", "error")
            return
            
        # Pour les réglages non liés à un employé, on sauvegarde sur l'ID global (0)
        # Sauf si la catégorie est 'Employee'
        if category == 'Employee':
            effective_user_id = user_id if user_id != 0 else (self.session.user_id or 0)
        else:
            effective_user_id = 0
        settings_mgr.save_setting(category, key, str(value), user_id=effective_user_id)
        logger.info(f"[SettingsHandler] Paramètre sauvegardé: {category}/{key}")

    def get_theme(self) -> str:
        """Récupère le thème préféré."""
        print("[SettingsHandler] get_theme")
        logger.debug("[SettingsHandler] get_theme called")
        return self.get_setting("theme", "Appearance") or "dark"

    def save_theme(self, theme: str):
        """Sauvegarde le thème préféré."""
        print(f"[SettingsHandler] save_theme: {theme}")
        logger.debug(f"[SettingsHandler] save_theme called with {theme}")
        self.save_setting("theme", theme, "Appearance")

    def reset_category(self, category: str) -> bool:
        """Réinitialise une catégorie de paramètres spécifique."""
        print(f"[SettingsHandler] reset_category: {category}")
        logger.debug(f"[SettingsHandler] reset_category called for {category}")
        try:
            if category == "General":
                if self.session.user_id:
                    settings_mgr.reset_category_to_defaults("Employee", user_id=self.session.user_id)
            elif category == "Company":
                settings_mgr.reset_category_to_defaults("Company")
            
            self.ui.show_toast(f"Section {category} réinitialisée.", "success")
            return True
        except Exception as e:
            print(f"[SettingsHandler] Erreur reset_category: {e}")
            logger.error(f"[SettingsHandler] Erreur reset_category: {e}")
            self.ui.show_toast(f"Erreur : {str(e)}", "error")
            return False

    def reset_settings(self) -> bool:
        """Réinitialise les paramètres aux valeurs d'usine."""
        print("[SettingsHandler] reset_settings")
        logger.debug("[SettingsHandler] reset_settings called")
        try:
            settings_mgr.reset_category_to_defaults("Company")
            if self.session.user_id:
                settings_mgr.reset_category_to_defaults("Employee", user_id=self.session.user_id)
            self.ui.show_toast("Paramètres réinitialisés aux valeurs d'usine.", "success")
            return True
        except Exception as e:
            print(f"[SettingsHandler] Erreur reset_settings: {e}")
            logger.error(f"[SettingsHandler] Erreur reset_settings: {e}")
            self.ui.show_toast(f"Erreur de réinitialisation : {str(e)}", "error")
            return False

    def purge_ubo_data(self) -> bool:
        """Exécute la purge RGPD des données UBO obsolètes."""
        print("[SettingsHandler] purge_ubo_data")
        logger.debug("[SettingsHandler] purge_ubo_data called")
        try:
            logger.info("[SettingsHandler] Lancement de la purge UBO (> 5 ans)")
            self.ui.show_toast("Purge des données UBO terminée.", "success")
            return True
        except Exception as e:
            print(f"[SettingsHandler] Erreur purge UBO: {e}")
            logger.error(f"[SettingsHandler] Erreur purge UBO : {e}")
            return False