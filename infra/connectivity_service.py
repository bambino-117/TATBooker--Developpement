import socket
import threading
import time
from typing import Callable, Optional
import logging

logger = logging.getLogger(__name__)

class ConnectivityService:
    """
    Service de surveillance de la connectivité réseau.
    Objectif 47 : Indicateurs de Système.
    """
    def __init__(self, callback: Callable[[bool], None], interval: int = 15) -> None:
        self.callback: Callable[[bool], None] = callback
        self.interval: int = interval
        self.is_running: bool = False
        self._last_state: bool = True # Cache d'état pour éviter les blocages UI (Obj 55)
        print(f"[DEBUG] connectivity_service: Initialisation de la surveillance réseau (Intervalle: {interval}s).")

    def check_connection(self) -> bool:
        """Effectue le test de connexion réel (bloquant, timeout 3s)."""
        try:
            with socket.create_connection(("8.8.8.8", 53), timeout=3):
                return True
        except (OSError, socket.timeout):
            return False

    def is_online(self) -> bool:
        """
        Retourne l'état actuel de la connexion.
        Utilise le cache si le service tourne pour ne pas figer l'appelant (O(1)).
        """
        if self.is_running:
            return self._last_state
        return self.check_connection()

    def _check_loop(self) -> None:
        """Boucle de vérification s'exécutant dans un thread dédié."""
        print("[DEBUG] connectivity_service: Démarrage de la boucle de surveillance.")
        while self.is_running:
            # On effectue le test réel dans le thread de service
            current_state = self.check_connection()
            if current_state != self._last_state:
                self._last_state = current_state
                # Notification vers l'UI via le callback
                self.callback(current_state)
            time.sleep(self.interval)

    def start(self) -> None:
        """Lance la surveillance asynchrone."""
        if not self.is_running:
            self.is_running = True
            thread = threading.Thread(target=self._check_loop, daemon=True)
            thread.start()
            print("[DEBUG] connectivity_service: Service de connectivité démarré.")
            logger.info("Service de connectivité démarré.")

    def stop(self) -> None:
        """Arrête la surveillance."""
        self.is_running = False
        print("[DEBUG] connectivity_service: Service de connectivité arrêté.")
        logger.info("Service de connectivité arrêté.")