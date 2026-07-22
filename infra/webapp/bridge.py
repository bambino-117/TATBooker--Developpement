import logging
from typing import TYPE_CHECKING, Dict, Any

if TYPE_CHECKING:
    from infra.service_locator import ServiceLocator
    from infra.webapp.ui_delegate import WebUIDelegate

logger = logging.getLogger(__name__)

class Bridge:
    """
    Routeur API qui distribue les appels du frontend (JS) vers les
    contrôleurs backend (Handlers) appropriés.
    Conforme à la refactorisation de l'Objectif 64.
    """
    def __init__(self, services: "ServiceLocator", ui_delegate: "WebUIDelegate"):
        self.handlers = {}
        self._auth_handler = None  # Injecté via register_handler
        self._settings_handler = None  # Injecté via register_handler
        logger.info(f"Bridge API initialisé avec les handlers : {list(self.handlers.keys())}")

    def register_handler(self, name: str, handler) -> None:
        self.handlers[name] = handler
        # Raccourcis pour les handlers critiques
        if name == 'auth':
            self._auth_handler = handler
        elif name == 'settings':
            self._settings_handler = handler
        logger.info(f"Handler '{name}' enregistré dans le Bridge.")

    # --- Méthodes directes appelées par splash.js via window.pywebview.api ---

    def login(self, username: str, password: str):
        """Point d'entrée direct pour l'authentification depuis le splash."""
        if self._auth_handler:
            return self._auth_handler.login(username, password)
        return {"success": False, "error": "AuthHandler non initialisé"}

    def getCurrentUser(self):
        """Requis par api.js pour vérifier que le bridge est prêt."""
        if self._auth_handler:
            return self._auth_handler.get_current_user()
        return None

    def is_backend_ready(self) -> bool:
        """Indiqué au splash que le backend est opérationnel."""
        return True

    def getSetting(self, key: str, category: str = 'Company', user_id: int = 0):
        """Accès direct aux settings depuis le splash (version)."""
        if self._settings_handler:
            return self._settings_handler.get_setting(key, category, user_id)
        import datas.settings_service as s
        return s.get_setting(category, key)

    def execute(self, handler_name: str, method_name: str, payload: Dict[str, Any] = None) -> Any:
        """
        Point d'entrée unique pour l'API JS.
        Ex: window.pywebview.api.execute('prospect', 'handle_web_lead', {...})
        """
        logger.debug(f"Appel API reçu -> Handler: {handler_name}, Méthode: {method_name}")
        handler = self.handlers.get(handler_name)
        if not handler:
            logger.error(f"Handler API '{handler_name}' non trouvé.")
            return {"success": False, "error": f"Handler '{handler_name}' non trouvé."}

        method = getattr(handler, method_name, None)
        if not callable(method):
            logger.error(f"Méthode API '{method_name}' non trouvée ou non appelable dans '{handler_name}'.")
            return {"success": False, "error": f"Méthode '{method_name}' non trouvée."}

        if payload is None:
            return method()
        # Essai kwargs si payload est un dict, sinon passage direct
        if isinstance(payload, dict):
            try:
                return method(**payload)
            except TypeError:
                return method(payload)
        return method(payload)