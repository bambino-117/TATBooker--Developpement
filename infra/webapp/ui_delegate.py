import logging
import json
import webview
from typing import Any, Callable, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

class WebUIDelegate:
    """
    Délégué UI pour rediriger les appels backend vers le frontend JS via pywebview.
    Gère les boîtes de dialogue natives et les notifications UI.
    """
    def __init__(self, window: Optional[webview.Window] = None):
        self.window = window
        self._serializable = False  # Empêche la sérialisation récursive si injecté dans le bridge
        print("[WebUIDelegate] Initialisé.")
        logger.debug("[WebUIDelegate] Instance créée.")

    def set_status(self, message: str, level: str = "info"):
        """Met à jour la barre d'état via App.setStatus."""
        print(f"[WebUIDelegate] set_status appelé: {message} ({level})")
        logger.debug(f"[WebUIDelegate] set_status: {message}")
        if self.window:
            json_msg = json.dumps(message)
            self.window.evaluate_js(f"if(window.App) window.App.setStatus({json_msg}, '{level}')")

    def show_toast(self, message: str, level: str = "info"):
        """Affiche un toast via App.showToast."""
        print(f"[WebUIDelegate] show_toast appelé: {message} ({level})")
        logger.info(f"[WebUIDelegate] Notification Toast ({level}): {message}")
        if self.window:
            json_msg = json.dumps(message)
            self.window.evaluate_js(f"if(window.App) window.App.showToast({json_msg}, '{level}')")

    def ask_open_file(self, title: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sélection de fichier natif via pywebview."""
        print(f"[WebUIDelegate] ask_open_file appelé: {title}")
        logger.info(f"[WebUIDelegate] Ouverture dialogue fichier: {title}")
        if self.window:
            # Conversion du format (nom, ext) vers le format pywebview 'Nom (*.ext)'
            pw_types = tuple(f"{name} ({ext})" for name, ext in file_types)
            result = self.window.create_file_dialog(webview.OPEN_DIALOG, allow_multiple=False, file_types=pw_types)
            res = result[0] if result else None
            print(f"[WebUIDelegate] Résultat sélection: {res}")
            return res
        return None

    def ask_save_as_file(self, title: str, initial_file: str, file_types: List[Tuple[str, str]]) -> Optional[str]:
        """Ouvre un dialogue de sauvegarde de fichier natif."""
        print(f"[WebUIDelegate] ask_save_as_file appelé: {title} (Défaut: {initial_file})")
        logger.info(f"[WebUIDelegate] Ouverture dialogue sauvegarde: {title}")
        if self.window:
            pw_types = tuple(f"{name} ({ext})" for name, ext in file_types)
            result = self.window.create_file_dialog(webview.SAVE_DIALOG, save_filename=initial_file, file_types=pw_types)
            res = result if isinstance(result, str) else (result[0] if result else None)
            print(f"[WebUIDelegate] Résultat sauvegarde: {res}")
            return res
        return None

    def ask_yes_no(self, title: str, message: str) -> bool:
        """Demande confirmation via window.confirm (ignore le titre en mode Web)."""
        print(f"[WebUIDelegate] ask_yes_no appelé: {message}")
        logger.info(f"[WebUIDelegate] Demande de confirmation: {message}")
        if self.window:
            # window.confirm retourne un booléen directement depuis le JS
            return self.window.evaluate_js(f"confirm({json.dumps(message)})")
        return True

    def update_network_indicator(self, is_online: bool):
        """Met à jour l'icône de connexion dans l'interface JS (SessionManager)."""
        print(f"[WebUIDelegate] update_network_indicator: {'ONLINE' if is_online else 'OFFLINE'}")
        logger.debug(f"[WebUIDelegate] Mise à jour indicateur réseau: {is_online}")
        if self.window:
            state = 'true' if is_online else 'false'
            self.window.evaluate_js(f"if(window.SessionManager) window.SessionManager.updateConnectionStatus({state});")

    def run_on_main_thread(self, func: Callable[..., Any], *args: Any) -> None:
        """
        Exécute une fonction sur le thread principal.
        En pywebview, les appels JS sont thread-safe, l'exécution est directe.
        """
        print(f"[WebUIDelegate] run_on_main_thread: {func.__name__}")
        logger.debug(f"[WebUIDelegate] Exécution thread principal: {func.__name__}")
        func(*args)

    def show_feedback(self, title: str, message: str, level: str = "info"):
        """Alias pour show_toast pour compatibilité ascendante avec AppController."""
        print(f"[WebUIDelegate] show_feedback: {title} | {message}")
        logger.debug(f"[WebUIDelegate] show_feedback: {title} | {message}")
        self.show_toast(f"{title}: {message}", level.lower())

    def notify(self, message: str, level: str = "info") -> None:
        """Alias pour show_toast."""
        print(f"[WebUIDelegate] notify: {message}")
        logger.debug(f"[WebUIDelegate] notify: {message}")
        self.show_toast(message, level)

    def _update_network_activity_count(self, delta: int):
        """Stub pour compatibilité historique (utilisé pour les spinners globaux)."""
        print(f"[WebUIDelegate] _update_network_activity_count: {delta}")
        logger.debug(f"[WebUIDelegate] Network activity delta: {delta}")
        pass

    def set_window(self, window: webview.Window):
        """Injecte dynamiquement la fenêtre après le bootstrapping."""
        print(f"[WebUIDelegate] Fenêtre injectée: {type(window).__name__}")
        logger.debug("[WebUIDelegate] Mise à jour de la référence window.")
        self.window = window