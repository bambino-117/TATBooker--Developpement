import logging
from typing import Any
from functools import wraps
import infra.permission_service as permission_service

logger = logging.getLogger(__name__)

def require_permission(action: str):
    """
    Décorateur universel pour les contrôleurs.
    Valide les droits d'accès via le système de permissions centralisé.
    Supporte BaseController (via _ui) et AppController (via SessionManager singleton).
    """
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            ui = getattr(self, '_ui', None)
            orchestrator = getattr(self, '_ui_orchestrator', None)

            # Résolution du rôle et de l'id utilisateur
            role = getattr(ui, 'current_user_role', None)
            user_id = getattr(ui, 'current_user_id', None)

            if role is None or user_id is None:
                # Fallback : SessionManager singleton
                from infra.webapp.session_manager import SessionManager
                session = SessionManager()
                role = session.role
                user_id = session.user_id

            if role is None:
                logger.error(f"Contexte d'exécution invalide pour {self.__class__.__name__}")
                return None

            if not permission_service.is_allowed(role, action, user_id):
                if orchestrator:
                    orchestrator._show_feedback(
                        "Accès Refusé",
                        f"Permission '{action}' insuffisante pour exécuter cette action.",
                        "ERROR"
                    )
                return None
            return func(self, *args, **kwargs)
        return wrapper
    return decorator

class BaseController:
    """
    Socle commun pour les sous-contrôleurs spécialisés (Tour, Staff, Partner, etc.).
    Centralise l'accès aux services et à l'orchestration UI via l'Objectif 68.
    """
    def __init__(self, service_locator: Any, ui_orchestrator: Any) -> None:
        self._service_locator = service_locator
        self._ui_orchestrator = ui_orchestrator
        # Raccourci vers le délégué UI pour les décorateurs et accès rapides
        self._ui = getattr(ui_orchestrator, 'ui', ui_orchestrator) if ui_orchestrator else None
        logger.debug(f"Sous-contrôleur initialisé : {self.__class__.__name__}")

    def get_service(self, name: str) -> Any:
        """Récupère un service du ServiceLocator."""
        return self._service_locator.get(name)

    def record_activity(self, action: str, details: str = "", category: str = "INFO") -> None:
        """Enregistre une action dans le journal d'audit de manière simplifiée."""
        from infra.activity_service import record_activity as audit_record
        user_id = self._ui.current_user_id if self._ui else 0
        audit_record(user_id, action, details, category)