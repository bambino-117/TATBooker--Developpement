import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ServiceLocator:
    """
    Un conteneur de services simple pour gérer l'enregistrement et la récupération
    des instances de services.
    """
    def __init__(self):
        self._services: Dict[str, Any] = {}
        print("[DEBUG] service_locator: Initialisation du ServiceLocator.")

    def register(self, name: str, service_instance: Any, overwrite: bool = False):
        """
        Enregistre une instance de service sous un nom donné.
        Lève une ValueError si un service est déjà enregistré et que overwrite est False.
        """
        if name in self._services and not overwrite:
            print(f"[ERROR] service_locator: Échec de l'enregistrement : le service '{name}' est déjà présent.")
            logger.error(f"[SERVICE_LOCATOR] Échec de l'enregistrement : le service '{name}' est déjà présent.")
            raise ValueError(f"Service '{name}' already registered.")
        self._services[name] = service_instance
        print(f"[DEBUG] service_locator: Service '{name}' enregistré.")
        logger.debug(f"[SERVICE_LOCATOR] Service '{name}' enregistré avec succès.")

    def get(self, name: str) -> Any:
        """
        Récupère une instance de service par son nom.
        Lève une ValueError si le service n'est pas trouvé.
        """
        service = self._services.get(name)
        if service is None:
            logger.error(f"[SERVICE_LOCATOR] Erreur critique : Service '{name}' demandé mais introuvable.")
            raise ValueError(f"Service '{name}' not found.")
        return service

    def has(self, name: str) -> bool:
        """Vérifie si un service est enregistré."""
        return name in self._services

    def clear(self):
        """Efface tous les services enregistrés (utile pour les tests)."""
        self._services.clear()
        print("[DEBUG] service_locator: Registre des services vidé.")
        logger.info("[SERVICE_LOCATOR] Registre des services vidé.")