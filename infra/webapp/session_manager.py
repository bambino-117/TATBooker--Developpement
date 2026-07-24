import logging
import threading
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

class SessionManager:
    """
    Gère l'état de la session utilisateur de manière thread-safe.
    Centralise l'identifiant, le rôle et les permissions de l'utilisateur connecté.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        print("[SessionManager] Appel de __new__.")
        logger.debug("[SessionManager] Entrée dans __new__.")
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(SessionManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        print("[SessionManager] Appel de __init__.")
        logger.debug("[SessionManager] Entrée dans __init__.")
        if self._initialized:
            return
        self._user_id: Optional[int] = None
        self._username: Optional[str] = None
        self._role: Optional[str] = None
        self._permissions: List[str] = []
        self._session_lock = threading.RLock() # Utilisation de RLock pour permettre l'acquisition multiple par le même thread
        self._initialized = True
        logger.info("[SessionManager] Initialisé.")
        logger.debug("[SessionManager] Sortie de __init__.")

    def set_user(self, user_id: int, username: str, role: str, permissions: Optional[List[str]] = None):
        """Définit les informations de l'utilisateur avec verrouillage de session."""
        print(f"[SessionManager] set_user appelé pour {username}.")
        logger.debug(f"[SessionManager] Entrée dans set_user pour {username}.")
        with self._session_lock:
            self._user_id = user_id
            self._username = username
            self._role = role
            self._permissions = permissions or []
            logger.info(f"[SessionManager] Session établie pour : {username} (Rôle: {role})")
        logger.debug("[SessionManager] Sortie de set_user.")

    def clear(self):
        """Réinitialise la session (Déconnexion)."""
        print("[SessionManager] clear appelé.")
        logger.debug("[SessionManager] Entrée dans clear.")
        with self._session_lock:
            self._user_id = None
            self._username = None
            self._role = None
            self._permissions = []
            logger.info("[SessionManager] Session vidée.")
        logger.debug("[SessionManager] Sortie de clear.")

    @property
    def user_id(self) -> Optional[int]:
        logger.debug("[SessionManager] Accès à user_id.")
        with self._session_lock:
            return self._user_id

    @property
    def username(self) -> Optional[str]:
        logger.debug("[SessionManager] Accès à username.")
        with self._session_lock:
            return self._username

    @property
    def role(self) -> Optional[str]:
        logger.debug("[SessionManager] Accès à role.")
        with self._session_lock:
            return self._role

    @property
    def permissions(self) -> List[str]:
        logger.debug("[SessionManager] Accès à permissions.")
        with self._session_lock:
            return list(self._permissions)

    def get_session_info(self) -> Optional[Dict[str, Any]]:
        """Retourne un dictionnaire sérialisable de la session actuelle."""
        print("[SessionManager] get_session_info appelé.")
        logger.debug("[SessionManager] Entrée dans get_session_info.")
        with self._session_lock:
            if not self._user_id:
                logger.debug("[SessionManager] Pas de session active.")
                return None
            logger.debug("[SessionManager] Session active trouvée.")
            return {
                "id": self._user_id,
                "username": self._username,
                "role": self._role,
                "permissions": self._permissions
            }
        logger.debug("[SessionManager] Sortie de get_session_info.")
    
    def start_session(self, user_session: Dict[str, Any]) -> None:
        """Démarre une session avec les informations utilisateur."""
        print(f"[SessionManager] start_session appelé pour {user_session.get('username')}")
        logger.debug(f"[SessionManager] Entrée dans start_session pour {user_session.get('username')}")
        self.set_user(
            user_id=user_session.get('user_id'),
            username=user_session.get('username'),
            role=user_session.get('role'),
            permissions=user_session.get('permissions', [])
        )
        logger.debug("[SessionManager] Sortie de start_session.")
    
    def is_active(self) -> bool:
        """Vérifie si une session est active."""
        logger.debug("[SessionManager] is_active appelé.")
        with self._session_lock:
            return self._user_id is not None
    
    def get_user_id(self) -> Optional[int]:
        """Retourne l'ID de l'utilisateur connecté."""
        logger.debug("[SessionManager] get_user_id appelé.")
        with self._session_lock:
            return self._user_id