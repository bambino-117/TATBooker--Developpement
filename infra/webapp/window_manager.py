import logging
import json
import webview
from typing import Optional

logger = logging.getLogger(__name__)

class WindowManager:
    """
    Gère le cycle de vie et la visibilité des fenêtres de l'application (Splash/Login et Main).
    Centralise la logique de transition et les interactions bas niveau avec pywebview.
    """
    _instance = None

    def __new__(cls):
        print("[WindowManager] Appel de __new__.")
        if cls._instance is None:
            cls._instance = super(WindowManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        print("[WindowManager] Appel de __init__.")
        if self._initialized:
            return
        self.login_window: Optional[webview.Window] = None
        self.main_window: Optional[webview.Window] = None
        self._initialized = True
        logger.info("[WindowManager] Initialisé.")

    def set_windows(self, login: webview.Window, main: webview.Window):
        """Enregistre les instances de fenêtres pywebview."""
        print(f"[WindowManager] set_windows appelé. Login: {type(login).__name__}, Main: {type(main).__name__}")
        logger.debug("[WindowManager] Enregistrement des références de fenêtres.")
        self.login_window = login
        self.main_window = main

    def show_main_window(self) -> bool:
        """
        Effectue la transition visuelle : affiche la fenêtre principale et masque le splash/login.
        """
        print("[WindowManager] show_main_window appelé.")
        logger.info("[WindowManager] Exécution de la transition vers la fenêtre principale.")
        
        success = True
        if self.main_window:
            try:
                # Affichage de la fenêtre principale
                if hasattr(self.main_window, 'show'):
                    self.main_window.show()
                    print("[WindowManager] Appel de main_window.show().")
                
                # Focus ou mise au premier plan
                if hasattr(self.main_window, 'bring_to_front'):
                    self.main_window.bring_to_front()
                    print("[WindowManager] Appel de main_window.bring_to_front().")
                
                logger.debug("[WindowManager] Fenêtre principale affichée.")
            except Exception as e:
                print(f"[WindowManager] ERREUR affichage main_window: {e}")
                logger.error(f"[WindowManager] Échec show main_window: {e}")
                success = False

        if self.login_window:
            try:
                if hasattr(self.login_window, 'hide'):
                    self.login_window.hide()
                    print("[WindowManager] Appel de login_window.hide().")
                    logger.debug("[WindowManager] Fenêtre de login masquée.")
            except Exception as e:
                print(f"[WindowManager] ERREUR masquage login_window: {e}")
                logger.warning(f"[WindowManager] Impossible de masquer la fenêtre de login : {e}")
        
        return success

    def log_to_splash(self, message: str):
        """Envoie un log au Splashscreen JS de la fenêtre de login."""
        print(f"[WindowManager] log_to_splash: {message}")
        logger.debug(f"[WindowManager] Log vers Splash : {message}")
        if self.login_window:
            try:
                # Utilisation de json.dumps pour échapper proprement le message
                self.login_window.evaluate_js(f"if(window.Splash) window.Splash.log({json.dumps(message)})")
            except Exception as e:
                logger.error(f"[WindowManager] Erreur evaluate_js sur Splash: {e}")

    def close_all(self):
        """Ferme proprement toutes les fenêtres gérées."""
        print("[WindowManager] close_all appelé.")
        logger.info("[WindowManager] Fermeture de l'application.")
        if self.main_window:
            self.main_window.destroy()
        if self.login_window:
            self.login_window.destroy()